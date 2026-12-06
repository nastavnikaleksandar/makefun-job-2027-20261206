"""make.fun "Your Job in 2027: The Sharpest Line" entrypoint.

Writes exactly ONE_LINER to /output/entry.txt, UTF-8, no trailing newline,
atomically via a temporary file and os.replace, chmod 0644 before replacement.
Cleanup only temp on failure. Never remove/recreate/chmod /output itself.

Resolve MAKEFUN_OUTPUT_DIR > OUTPUT_DIR > /output.
For custom output dirs create them; for /output require it already exists.
No stdout/stderr on success, no network, randomness, external packages,
local repo imports, runtime model calls, or extra files written.
"""

import os
import sys
import tempfile

# The sharpest line about what AI will do to CS education/teaching by 2027
ONE_LINER = "By 2027, CS TAs will fail students who can't debug without Copilot, then cry when those students become their TAs."


def validate_sentence(sentence):
    """Validate a sentence meets the entry constraints.

    Rejects:
    - Empty or whitespace-only text
    - Carriage return (CR) or line feed (LF) characters
    - Sentences longer than 140 Unicode characters

    Accepts:
    - The exact 114-character candidate, preserved byte-for-byte

    Args:
        sentence: The sentence to validate (str).

    Returns:
        True if valid.

    Raises:
        ValueError: If the sentence fails any constraint.
    """
    if not sentence or not sentence.strip():
        raise ValueError("Sentence must not be empty or whitespace-only")

    if "\r" in sentence or "\n" in sentence:
        raise ValueError("Sentence must not contain CR or LF characters")

    if len(sentence) > 140:
        raise ValueError("Sentence must not exceed 140 Unicode characters")

    return True


def resolve_output_dir(env=None):
    """Resolve the output directory from environment variables.

    Priority: MAKEFUN_OUTPUT_DIR > OUTPUT_DIR > /output
    If /output is used and doesn't exist, exits with error.
    Custom directories are created if needed.

    Args:
        env: Optional dict of environment variables to use instead of os.environ.

    Returns:
        The output directory path.
    """
    if env is not None:
        makefun_output_dir = env.get("MAKEFUN_OUTPUT_DIR")
        output_dir = env.get("OUTPUT_DIR")
    else:
        makefun_output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
        output_dir = os.environ.get("OUTPUT_DIR")

    if makefun_output_dir:
        out_dir = makefun_output_dir
        os.makedirs(out_dir, exist_ok=True)
    elif output_dir:
        out_dir = output_dir
        os.makedirs(out_dir, exist_ok=True)
    else:
        out_dir = "/output"
        if not os.path.isdir(out_dir):
            print(f"Error: /output directory does not exist", file=sys.stderr)
            sys.exit(1)

    return out_dir


def write_entry(sentence, output_dir):
    """Write the entry atomically to entry.txt in the output directory.

    Uses a temporary file in the same directory, writes UTF-8 without trailing newline,
    sets mode 0644, and atomically replaces the destination.
    On failure, removes the temporary file and leaves the destination untouched.

    Args:
        sentence: The sentence to write (UTF-8, no trailing newline).
        output_dir: The directory to write the entry to.

    Returns:
        True on success.

    Raises:
        ValueError: If the sentence fails validation.
        Exception: If writing fails, the temporary file is cleaned up.
    """
    validate_sentence(sentence)

    entry_path = os.path.join(output_dir, "entry.txt")

    # Create a temporary file in the same directory as the destination
    fd, tmp_path = tempfile.mkstemp(dir=output_dir, suffix=".tmp")
    try:
        # Write the sentence (UTF-8, no trailing newline)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(sentence)

        # Set permissions before replacement
        os.chmod(tmp_path, 0o644)

        # Atomically replace
        os.replace(tmp_path, entry_path)

        return True
    except Exception:
        # Cleanup temp on failure; don't touch the destination
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main():
    """Run the entrypoint: resolve output dir and write the ONE_LINER."""
    out_dir = resolve_output_dir()
    write_entry(ONE_LINER, out_dir)


# Module-level execution: run when python3 main.py is used
if __name__ == "__main__":
    main()