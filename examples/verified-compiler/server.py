"""A web page for the verified compiler in x86-model/x86-demo. Run it in WSL: python3 server.py"""
import html
import os
import re
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

COMPILE = Path(os.environ.get(
    "COMPILE", Path.home() / "rattle/x86-model/x86-demo/.lake/build/bin/compile"))
CODE_START = 64 + 2 * 56  # the ELF headers, `headerSize` in Compiler.lean
OPS = {"neg", "not", "add", "sub", "mul", "and", "or", "xor"}
PAGE = Path(__file__).with_name("page.html")


def build(expression):
    """Compile and run. Return the file, its output and the listing. ValueError for bad input."""
    words = expression.split()
    if not 0 < len(words) <= 200:
        raise ValueError("Enter 1 to 200 words.")
    for word in words:
        if word not in OPS and not re.fullmatch(r"-?[0-9]{1,19}", word):
            raise ValueError(f"“{word}” is not a number or an operator.")
    made = subprocess.run([COMPILE, *words], capture_output=True, timeout=10)
    if made.returncode:
        raise ValueError("The compiler refused the expression. Put the operands before each "
                         "operator. Each number must fit in 64 bits.")
    with tempfile.TemporaryDirectory() as folder:
        program = Path(folder, "program")
        program.write_bytes(made.stdout)
        program.chmod(0o700)
        ran = subprocess.run([program], capture_output=True, text=True, timeout=10, check=True)
        listing = subprocess.run(
            ["objdump", "-D", "-w", "-b", "binary", "-m", "i386:x86-64",
             f"--start-address={CODE_START}", program],
            capture_output=True, text=True, timeout=10, check=True).stdout
    return made.stdout, ran.stdout.strip(), listing.split("<.data", 1)[-1].split("\n", 1)[-1]


def render(expression):
    show = html.escape
    try:
        data, output, listing = build(expression)
        result = (
            f'<p class="output" aria-label="Output">{show(output)}</p>'
            f"<p>The compiler made a program of {len(data)} bytes. Your processor ran it, and it "
            f"printed this number.</p><h2>The machine code</h2><p>The first {CODE_START} bytes are "
            f"the file header. The other {len(data) - CODE_START} bytes are these instructions. "
            "The left column is the position, then the bytes, then the instruction.</p>"
            f'<pre tabindex="0">{show(listing.rstrip())}</pre>')
    except ValueError as error:
        result = f'<p class="error" role="alert">{show(str(error))}</p>'
    return PAGE.read_text("utf-8").replace("{{expression}}", show(expression)).replace("{{result}}", result)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":
            return self.send_error(404)
        body = render(parse_qs(url.query).get("e", ["1 2 add 7 mul neg"])[0]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def test():
    for expression, expected in {
        "1 2 add 7 mul neg": "-21", "5": "5", "2 3 sub": "-1", "6 3 and 8 or 1 xor not": "-12",
        "9223372036854775807 1 add": "-9223372036854775808",
    }.items():
        assert build(expression)[1] == expected, expression
    for bad in ("", "1 add", "x", "9223372036854775808", "<b>", "1 " * 201):
        try:
            build(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad!r}")
    assert "<b>" not in render("<b>")
    print("PASS: 5 expressions correct, 6 bad inputs refused.")


if __name__ == "__main__":
    if not COMPILE.exists():
        sys.exit(f"No compiler at {COMPILE}. See README.md.")
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        port = int(sys.argv[1]) if sys.argv[1:] else 8765
        print(f"Open http://localhost:{port} . Press Ctrl+C to stop.", flush=True)
        HTTPServer(("127.0.0.1", port), Handler).serve_forever()
