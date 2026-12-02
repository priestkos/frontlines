"""Strip or remove HTML markup using the stdlib parser (not regex tag filters)."""
from __future__ import annotations

from html import escape
from html.parser import HTMLParser


class _PlainTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._chunks: list[str] = []

    def handle_data(self, data: str) -> None:
        self._chunks.append(data)

    def plain_text(self) -> str:
        return "".join(self._chunks)


def plain_text_from_html(html: str) -> str:
    """Return visible text, ignoring tags (handles odd casing and line breaks in markup)."""
    parser = _PlainTextParser()
    parser.feed(html)
    parser.close()
    return parser.plain_text()


_SKIP = frozenset({"script", "style"})


class _ScriptStyleRemover(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._chunks: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._skip:
            return
        if tag in _SKIP:
            self._skip += 1
            return
        parts = [f"<{tag}"]
        for name, value in attrs:
            if value is None:
                parts.append(f" {name}")
            else:
                parts.append(f' {name}="{escape(value, quote=True)}"')
        parts.append(">")
        self._chunks.append("".join(parts))

    def handle_endtag(self, tag: str) -> None:
        if tag in _SKIP:
            if self._skip:
                self._skip -= 1
            return
        if self._skip:
            return
        self._chunks.append(f"</{tag}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._skip:
            return
        if tag in _SKIP:
            self._skip += 1
            return
        parts = [f"<{tag}"]
        for name, value in attrs:
            if value is None:
                parts.append(f" {name}")
            else:
                parts.append(f' {name}="{escape(value, quote=True)}"')
        parts.append(" />")
        self._chunks.append("".join(parts))

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self._chunks.append(data)

    def handle_entityref(self, name: str) -> None:
        if not self._skip:
            self._chunks.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if not self._skip:
            self._chunks.append(f"&#{name};")

    def handle_comment(self, data: str) -> None:
        if not self._skip:
            self._chunks.append(f"<!--{data}-->")

    def html_without_script_style(self) -> str:
        return "".join(self._chunks)


def html_without_script_style(html: str) -> str:
    """Drop script and style subtrees, including variants regex filters often miss."""
    parser = _ScriptStyleRemover()
    parser.feed(html)
    parser.close()
    return parser.html_without_script_style()