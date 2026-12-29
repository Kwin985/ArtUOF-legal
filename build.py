import html
import re
from pathlib import Path

ROOT = Path(r"D:\HarmonyApp\ArtUOF")
OUT = Path(__file__).resolve().parent
DOCS = ROOT / "docs" / "launch"

STYLE = """
:root { color-scheme: light; }
* { box-sizing: border-box; }
body { margin: 0; padding: 32px 16px 56px; background: #eef4ff; color: #10213d;
  font-family: -apple-system, BlinkMacSystemFont, "HarmonyOS Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
  line-height: 1.75; -webkit-font-smoothing: antialiased; }
main { max-width: 860px; margin: 0 auto; background: #ffffff; border: 1px solid #d6e4ff;
  border-radius: 18px; padding: 36px clamp(20px, 5vw, 56px); box-shadow: 0 12px 36px rgba(23, 68, 150, .10); }
h1 { font-size: 28px; line-height: 1.3; margin: 0 0 8px; color: #0f2a57; }
h2 { font-size: 19px; margin: 30px 0 8px; padding-bottom: 6px; border-bottom: 1px solid #e1ecff; color: #14386f; }
p { margin: 10px 0; }
ul, ol { margin: 10px 0; padding-left: 1.5em; }
li { margin: 6px 0; }
strong { color: #1d5cff; }
code { background: #edf4ff; border-radius: 4px; padding: 1px 5px; font-size: .92em; }
.meta { color: #5d7191; font-size: 14px; margin-top: 0; }
footer { max-width: 860px; margin: 18px auto 0; text-align: center; color: #5d7191; font-size: 13px; }
a { color: #1d5cff; }
@media (max-width: 560px) { body { padding: 14px 8px 32px; } main { border-radius: 12px; padding: 22px 18px; } h1 { font-size: 23px; } }
"""


def inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return text


def render(md: str) -> tuple[str, str]:
    lines = md.splitlines()
    title = "UOF全能王"
    body: list[str] = []
    mode = None
    for raw in lines:
        line = raw.rstrip()
        if not line:
            if mode in ("ul", "ol"):
                body.append(f"</{mode}>")
                mode = None
            continue
        if line.startswith(">"):
            continue
        if line.startswith("---"):
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            body.append(f"<h1>{inline(title)}</h1>")
        elif line.startswith("## "):
            if mode in ("ul", "ol"):
                body.append(f"</{mode}>")
                mode = None
            body.append(f"<h2>{inline(line[3:].strip())}</h2>")
        elif line.startswith("### "):
            body.append(f"<h3>{inline(line[4:].strip())}</h3>")
        elif line.startswith("- "):
            if mode != "ul":
                if mode:
                    body.append(f"</{mode}>")
                body.append("<ul>")
                mode = "ul"
            body.append(f"<li>{inline(line[2:].strip())}</li>")
        elif re.match(r"^\d+\.\s+", line):
            if mode != "ol":
                if mode:
                    body.append(f"</{mode}>")
                body.append("<ol>")
                mode = "ol"
            body.append(f"<li>{inline(re.sub(r'^\\d+\\.\\s+', '', line))}</li>")
        else:
            if mode in ("ul", "ol"):
                body.append(f"</{mode}>")
                mode = None
            body.append(f"<p>{inline(line.strip())}</p>")
    if mode in ("ul", "ol"):
        body.append(f"</{mode}>")
    page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{STYLE}</style>
</head>
<body>
<main>
{chr(10).join(body)}
</main>
<footer>UOF全能王 · 联系邮箱：kwin@citops.com</footer>
</body>
</html>
"""
    return title, page


def build(src_name: str, out_name: str) -> None:
    title, page = render((DOCS / src_name).read_text(encoding="utf-8"))
    (OUT / out_name).write_text(page, encoding="utf-8")
    print(f"{out_name}: {len(page)} bytes / {title}")


if __name__ == "__main__":
    build("隐私政策.md", "privacy.html")
    build("用户协议.md", "terms.html")
