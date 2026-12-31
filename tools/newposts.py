"""Renders extra posts written after the original site export. Each source file is plain text with the structure of the pasted drafts."""
import html, re

def render(src_path):
    lines = [l.rstrip("\n") for l in open(src_path, encoding="utf-8")]
    title = lines[0].strip()
    out, faq = [], []
    i, mode = 1, "main"
    def esc(t):
        t = html.escape(t, quote=False)
        a = lambda u, x: f'<a href="{u}" target="_blank" rel="noopener">{x}</a>'
        t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: a(m.group(2), m.group(1)), t)
        def bare(m):
            u = m.group(1); tail = ""
            while u and u[-1] in ".,;:!?)": tail = u[-1] + tail; u = u[:-1]
            return a(u, u) + tail
        return re.sub(r'(?<!href=")(?<!">)(https?://[^\s<]+)', bare, t)
    def table(rows):
        head, body = rows[0], rows[1:]
        h = "".join(f'<th scope="col">{esc(c)}</th>' for c in head)
        b = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in body)
        return f'<div class="post-table"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
    pending_q = None
    while i < len(lines):
        t = lines[i].strip()
        if not t:
            i += 1; continue
        if t == "Key takeaways":
            out.append('<div class="key-takeaways"><h2>Key takeaways</h2><ul>')
            i += 1
            while i < len(lines) and (lines[i].startswith("- ") or not lines[i].strip()):
                if lines[i].startswith("- "): out.append(f"<li>{esc(lines[i][2:].strip())}</li>")
                i += 1
            out.append("</ul></div>")
            continue
        if t == "FAQ" or t.startswith("FAQ:"):
            head = t[4:].strip() if t.startswith("FAQ:") and t[4:].strip() else "Questions readers often ask"
            mode = "faq"; out.append(f"<h2>{esc(head)}</h2>"); i += 1; continue
        if "\t" in t:
            rows = []
            while i < len(lines) and "\t" in lines[i]:
                rows.append([c.strip() for c in lines[i].split("\t")]); i += 1
            out.append(table(rows)); continue
        is_q = t.endswith("?") and len(t) < 110
        if mode == "faq":
            if is_q:
                out.append(f"<h3>{esc(t)}</h3>"); pending_q = t
            else:
                out.append(f"<p>{esc(t)}</p>")
                if pending_q: faq.append((pending_q, t)); pending_q = None
        else:
            if is_q: out.append(f"<h2>{esc(t)}</h2>")
            elif len(t) < 70 and not t.endswith((".", ":", '"')): out.append(f"<h3>{esc(t)}</h3>")
            else: out.append(f"<p>{esc(t)}</p>")
        i += 1
    return title, "\n".join(out), faq
