from __future__ import annotations

import ast
import sys
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class DependencyReport:
    stdlib_imports: list[str] = field(default_factory=list)
    local_imports: list[str] = field(default_factory=list)
    third_party_imports: list[str] = field(default_factory=list)


class DependencyAnalyzer:
    def analyze_file(self, file_path: Path) -> DependencyReport:
        source = file_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(file_path))
        modules: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    modules.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules.add(node.module.split(".")[0])

        stdlib = set(getattr(sys, "stdlib_module_names", ()))
        local_prefixes = {"autonomous_builder", "config", "tests", "engine"}

        std_list: list[str] = []
        loc_list: list[str] = []
        ext_list: list[str] = []
        for mod in sorted(modules):
            if mod in local_prefixes:
                loc_list.append(mod)
            elif mod in stdlib:
                std_list.append(mod)
            else:
                ext_list.append(mod)

        return DependencyReport(stdlib_imports=std_list, local_imports=loc_list, third_party_imports=ext_list)
