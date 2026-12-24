import re


# Named groups of files, used as a PATTERN or in --include/--exclude, e.g. PY or BIN.
FILE_CLASSES: dict[str, re.Pattern[str]] = {}

# The files that `git status` lists. Not a regex on a name, so only as a PATTERN: see git_file/scanner.py.
GIT_FILE_CLASS = "GIT"

def looks_like_file_class(pattern: str) -> bool:
    return pattern.isupper() and pattern.isalpha()

def get_file_class_regex(name: str) -> re.Pattern[str] | None:
    return FILE_CLASSES.get(name)

def register_file_class(names: str | list[str], regex: re.Pattern[str]) -> None:
    if isinstance(names, str):
        names = [names]

    for name in names:
        if name in FILE_CLASSES:
            raise ValueError(f"File class '{name}' is already registered")

        FILE_CLASSES[name] = regex

def regex_for_extensions(*args: str) -> re.Pattern[str]:
    regex_str = "|". join([ re.escape(e) for e in args ])
    return re.compile(r"\.(?:" + regex_str + ")$")

register_file_class(["CPP"], regex_for_extensions(
    "c",
    "cc",
    "cpp",
    "cxx",
    "h",
    "hh",
    "hpp",
    "hxx",
    "inl",
    "ipp",
    "pc",
    "tcc",
    "xs",
))

register_file_class(["PY", "PYTHON"], regex_for_extensions(
    "kv",
    "py",
    "py3",
    "pyi",
))

register_file_class(["PL", "PERL"], regex_for_extensions(
    "PL",
    "cgi",
    "pl",
    "pm",
    "pod",
    "psgi",
    "t",
))

register_file_class(["JAVA"], regex_for_extensions(
    "gradle",
    "java",
    "properties",
    "xml",
))

register_file_class(["CFG"], regex_for_extensions(
    "cabal",
    "cfg",
    "cnf",
    "conf",
    "config",
    "env",
    "htaccess",
    "ini",
    "json",
    "md",
    "mf",
    "plist",
    "prefs",
    "properties",
    "rc",
    "toml",
    "txt",
    "xml",
    "xsl",
    "yaml",
    "yml",
))

register_file_class(["JS"], regex_for_extensions("js"))

register_file_class(["HTML"], regex_for_extensions(
    "css",
    "html",
    "svg",
    "xml",
    "xsd",
))

register_file_class(["BIN"], regex_for_extensions(
    "7z",
    "a",
    "apk",
    "bin",
    "cache",
    "class",
    "dat",
    "deb",
    "dex",
    "docx",
    "exe",
    "fit",
    "gif",
    "gz",
    "hi",
    "jar",
    "jpg",
    "lock",
    "o",
    "otf",
    "pcap",
    "pdf",
    "png",
    "rpm",
    "sqlite",
    "ttf",
    "woff",
    "xcf",
    "zip",
))

register_file_class("CMAKE", re.compile(r"(?:^CMakeLists\.txt|\.cmake)$"))

register_file_class("DOT", re.compile(r"^\."))

