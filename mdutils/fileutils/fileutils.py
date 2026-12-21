# Python
#
# This module implements a main class that allows to create markdown files, write in them or read.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2018 Dídac Coll


class MarkDownFile:
    """MarkDownFile class creates a new file of MarkDown extension.

    Features available are:
        - Create a file.
        - Rewrite a file with new data.
        - Write at the end of the file."""

    def __init__(self, name="", dirname: str | None = None):
        """Creates a markdown file, if name is not empty.
        :param str name: provide the file name or a path joinly with the file name. For example: `./my-path/my-file.md`.
        :param str dirname: use dirname if you want to provide the path separately from the name.
        If not you can specify the path directly on the name."""
        if name:
            self.dirname = dirname
            self.file_name = self._get_file_name(name, dirname)
            # Creates or empties the file. ``self.file`` stays set, closed, as before.
            with open(f"{self.file_name}", "w+", encoding="UTF-8") as self.file:
                pass

    def _get_file_name(self, name: str, dirname: str | None = None) -> str:
        if dirname:
            return f"{dirname}/{name}" if name.endswith(".md") else f"{dirname}/{name}.md"

        return name if name.endswith(".md") else f"{name}.md"

    def rewrite_all_file(self, data: str):
        """Rewrite all the data of a Markdown file by ``data``.

        :param str data: is a string containing all the data that is written in the markdown file.
        """
        with open(f"{self.file_name}", "w", encoding="utf-8") as self.file:
            self.file.write(data)

    def append_end(self, data: str):
        """Write at the last position of a Markdown file.

        :param str data: is a string containing all the data that is written in the markdown file.
        """
        with open(f"{self.file_name}", "a", encoding="utf-8") as self.file:
            self.file.write(data)

    def append_after_second_line(self, data: str):
        """Insert ``data`` as a new line after the file's second line.

        The file's existing line endings are kept as they are. The inserted text uses the line ending of the
        file's first line (``\\n`` if the file has none yet).

        :param str data: is a string containing all the data that is written in the markdown file.
        """
        with open(f"{self.file_name}", encoding="utf-8", newline="") as self.file:
            first_line = self.file.readline()
            second_line = self.file.readline()
            rest = self.file.read()

        line_ending = self._get_line_ending(first_line)
        head = first_line + second_line
        if head and not head.endswith(("\r\n", "\n", "\r")):
            head += line_ending
        data = data.replace("\r\n", "\n").replace("\n", line_ending)

        with open(f"{self.file_name}", "w", encoding="utf-8", newline="") as self.file:
            self.file.write(head + data + line_ending + rest)

    @staticmethod
    def _get_line_ending(line: str) -> str:
        for line_ending in ("\r\n", "\n", "\r"):
            if line.endswith(line_ending):
                return line_ending
        return "\n"

    @staticmethod
    def read_file(file_name: str) -> str:
        """Read a Markdown file using a file name. It is not necessary to add ``.md`` extension.

        :param file_name: Markdown file's name.
        :type file_name: str
        :return: return all file's data.
        :rtype: str"""

        if file_name.find(".md") == -1:
            file_name += ".md"

        with open(file_name, encoding="utf-8") as file:
            file_data = file.read()

        return file_data


if __name__ == "__main__":
    new_file = MarkDownFile("Example")
    new_file.rewrite_all_file(data="# Some Text Example")
