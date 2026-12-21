"""Static/company/why-us transforms for English routes."""


def render_static(main: str, route: str, *, body_overrides: dict[str, str]) -> str:
    if route == "/about/":
        from about_company_page import apply_body

        main = apply_body(main, "en")
    if route == "/why-us/":
        from why_us_source import augment

        main = augment(main, "en", owner_override=bool(body_overrides.get(route)))
    return main


