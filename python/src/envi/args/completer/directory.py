from envi.args.completer.base import Completer


class DirectoryCompleter(Completer):
    """
    Completes a directory path: the subdirectories that start with the typed name.
    """

    def complete(self, arg: str) -> list[str]:
        dir_part, prefix = self._split(arg)

        find_result, _ = self._scan_top(
            dir_part    = dir_part,
            prefix      = prefix,
            filter_file = lambda name: False,
            filter_dir  = self._dir_name_matches,
        )

        return [
            f"{dir_part}{name}"
                for name in sorted(r.dir_name for r in find_result.subdir_results)
        ]
