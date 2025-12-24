def compose_path(*segments: str) -> str:
    path = ('/'
            .join(segments)
            .replace('//', '/'))
    path = path[:-1] if path[-1] == '/' else path
    return path