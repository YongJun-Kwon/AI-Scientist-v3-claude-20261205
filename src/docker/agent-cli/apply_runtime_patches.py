"""Apply Gemini 4 capability fixes to @google/gemini-cli and error-path --usage fix to headless."""
from pathlib import Path
import glob
import re

gemini_chunks = sorted(glob.glob("/usr/local/lib/node_modules/@google/gemini-cli/bundle/chunk-*.js"))
mm_fn_pat = re.compile(
    r"(function supportsMultimodalFunctionResponse\(.*?)return /\^gemini-3\(\\\.\|-\|\$\)/\.test\(resolved\);",
    re.DOTALL,
)
modern_fn_pat = re.compile(
    r"function supportsModernFeatures\(model\)\s*\{\s*if\s*\(isGemini3Model\(model\)\)\s*return true;\s*return isCustomModel\(model\);\s*\}"
)
unescape_pat = re.compile(
    r"const aggressiveUnescape = !isGemini3Model\(resolvedModel, ([^)]+)\) && !isGemini2Model\(resolvedModel, \1\) && !isCustomModel\(resolvedModel, \1\);"
)
modern_replacement = (
    "function supportsModernFeatures(model) {\n"
    "  if (isGemini3Model(model))\n"
    "    return true;\n"
    "  if (/^gemini-(?:[4-9]|[0-9]{2,})(\\.|-|$)/.test(resolveModel(model)))\n"
    "    return true;\n"
    "  return isCustomModel(model);\n"
    "}"
)

patched_chunks = 0
for chunk_path_str in gemini_chunks:
    p = Path(chunk_path_str)
    src = p.read_text(encoding="utf-8")
    if "function supportsMultimodalFunctionResponse(" not in src:
        continue
    new_src, n1 = mm_fn_pat.subn(
        lambda m: m.group(1) + "return /^gemini-(?:[3-9]|[0-9]{2,})(\\.|-|$)/.test(resolved);",
        src,
        count=1,
    )
    assert n1 == 1, f"supportsMultimodalFunctionResponse patch failed in {p.name}"
    new_src, n2 = modern_fn_pat.subn(lambda _: modern_replacement, new_src, count=1)
    assert n2 == 1, f"supportsModernFeatures patch failed in {p.name}"
    new_src, n3 = unescape_pat.subn(
        lambda m: f"const aggressiveUnescape = !isGemini3Model(resolvedModel, {m.group(1)}) && !isGemini2Model(resolvedModel, {m.group(1)}) && !supportsModernFeatures(resolvedModel) && !isCustomModel(resolvedModel, {m.group(1)});",
        new_src,
        count=1,
    )
    assert n3 == 1, f"aggressiveUnescape patch failed in {p.name}"
    p.write_text(new_src, encoding="utf-8")
    patched_chunks += 1

assert patched_chunks >= 1, "No @google/gemini-cli chunks patched"

headless_cli = Path("/opt/headless/dist/cli.js")
hjs = headless_cli.read_text(encoding="utf-8")
old_err = """            if (piCompletion && parsed.usage)
                stdout(await finalUsageOutput());
            const agentError = piError ?? extractAgentError(parsed.agent, result.stdout);"""
new_err = """            if (parsed.usage) {
                const stdoutEndsWithNewline = result.stdoutEndsWithNewline ?? result.stdout.endsWith("\\n");
                const stdoutReceived = result.stdoutReceived ?? Boolean(result.stdout);
                if (stdoutReceived && !stdoutEndsWithNewline) {
                    stdout("\\n");
                }
                stdout(await finalUsageOutput());
            }
            const agentError = piError ?? extractAgentError(parsed.agent, result.stdout);"""
assert old_err in hjs, "headless cli.js error-path usage target not found"
headless_cli.write_text(hjs.replace(old_err, new_err, 1), encoding="utf-8")
print(f"Applied runtime patches cleanly (gemini_chunks={patched_chunks}, headless=1)")
