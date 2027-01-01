"""What a rule may read, and what it could not. Standard library only."""
import json

from . import layout


class Context:
    """Everything a rule may look at. Reading through it never changes the plugin.

    A file that could not be read is remembered, and so is every rule that asked for it.
    """

    def __init__(self, lay, options):
        self.layout = lay
        self.root = lay.root
        self.files = lay.files
        self.options = options
        self.cache = {}
        self.problems = {}  # (path, state) -> reason
        self._listed = set(lay.files)
        self._loaded = {}
        self._reasons = None
        self._manifest = None

    # -------------------------------------------------- what the running rule could not see

    def begin(self):
        self._reasons = []

    def end(self):
        reasons, self._reasons = self._reasons, None
        return reasons

    def incomplete(self, reason):
        """The running rule could not check everything it should."""
        if self._reasons is not None and reason not in self._reasons:
            self._reasons.append(reason)

    def quietly(self, work):
        """Run work shared between rules without charging it to the running one."""
        reasons, self._reasons = self._reasons, None
        try:
            return work()
        finally:
            self._reasons = reasons

    def problem(self, path, state, reason):
        self.problems.setdefault((path, state), reason)

    # -------------------------------------------------- files

    def _load(self, rel):
        """(bytes or None, state, reason). state is ok, excluded, missing, unsupported or unreadable."""
        if rel not in self._loaded:
            if layout.env_kind(rel):
                result = None, "excluded", "it is an environment file, which is never opened"
            elif rel not in self._listed:
                result = None, "missing", "it is not in the plugin"
            elif rel in self.layout.links:
                result = None, "unsupported", "it is a link, which is not followed"
            else:
                try:
                    data = layout.read_bytes(self.root, rel)
                except OSError:
                    result = None, "unreadable", "it could not be opened"
                else:
                    if data is None:
                        result = None, "unsupported", "it is not a regular file inside the plugin"
                    else:
                        result = data, "ok", None
            self._loaded[rel] = result
        return self._loaded[rel]

    def state(self, rel):
        return self._load(rel)[1]

    def data(self, rel):
        """The file's bytes, or None. Only a file that should have been readable makes a check incomplete."""
        data, state, reason = self._load(rel)
        if state == "unreadable" or (state == "unsupported" and rel not in self.layout.links):
            self.problem(rel, state, reason)
            self.incomplete("could not read %s: %s" % (rel, reason))
        elif state == "excluded" and rel in self._listed:
            self.problem(rel, state, reason)
        return data

    def required(self, rel):
        """Like data(), for a file a check depends on: any reason for not reading it counts."""
        data = self.data(rel)
        if data is None:
            state, reason = self._load(rel)[1:]
            self.problem(rel, state, reason)
            self.incomplete("could not inspect %s: %s" % (rel, reason))
        return data

    def is_text(self, rel):
        data = self.data(rel)
        if data is None:
            return False
        chunk = data[:8192]
        if b"\0" in chunk:
            return False
        try:
            chunk.decode("utf-8")
        except UnicodeDecodeError as exc:
            return exc.start >= len(chunk) - 3 and len(data) > 8192
        return True

    def text(self, rel):
        """The file as text, or None if it can't be read or is binary."""
        if not self.is_text(rel):
            return None
        return self.data(rel).decode("utf-8", "replace")

    def size(self, rel):
        try:
            return layout.file_size(self.root, rel)
        except OSError:
            self.problem(rel, "unreadable", "its size could not be read")
            self.incomplete("could not read the size of %s" % rel)
            return 0

    def exists(self, rel):
        return rel in self._listed

    # -------------------------------------------------- JSON

    def _parse(self, data):
        """(value, error)."""
        try:
            return json.loads(data.decode("utf-8")), None
        except RecursionError:
            return None, "it is nested too deeply to read"
        except (UnicodeDecodeError, ValueError) as exc:
            return None, str(exc)

    def _read_manifest(self):
        """(value or None, state, error) for plugin.json."""
        if self._manifest is None:
            data, state, reason = self._load(".claude-plugin/plugin.json")
            if data is None:
                self._manifest = None, state, "missing" if state == "missing" else reason
            else:
                value, error = self._parse(data)
                if error is None and not isinstance(value, dict):
                    error = "plugin.json is not a JSON object"
                self._manifest = (value, "ok", None) if error is None else (None, "invalid", error)
        value, state, error = self._manifest
        if state not in ("ok", "missing", "invalid"):
            self.problem(".claude-plugin/plugin.json", state, error)
            self.incomplete("could not read plugin.json: %s" % error)
        return self._manifest

    @property
    def manifest(self):
        """plugin.json as a dict, or None. A rule that asks for it and gets None has not been checked."""
        value, state, _ = self._read_manifest()
        if value is None:
            self.incomplete("plugin.json is %s" % state)
        return value

    @property
    def manifest_error(self):
        return self._read_manifest()[2]

    @property
    def manifest_state(self):
        return self._read_manifest()[1]

    def json_file(self, rel):
        """(value, error) for a JSON file a check depends on."""
        data = self.required(rel)
        if data is None:
            return None, self.state(rel)
        return self._parse(data)
