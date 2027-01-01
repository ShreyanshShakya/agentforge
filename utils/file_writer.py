import os
import re


def save_generated_project(
    content,
    output_dir="output/project"
):

    os.makedirs(
        output_dir,
        exist_ok=True
    )

    pattern = (
        r"FILE:\s*(.*?)\n"
        r"(.*?)"
        r"END_FILE"
    )

    matches = re.findall(
        pattern,
        content,
        re.DOTALL
    )

    for filename, file_content in matches:

        filename = filename.strip()

        # Path traversal protection: reject any filename that escapes output_dir
        safe_output = os.path.realpath(output_dir)
        safe_path = os.path.realpath(os.path.join(safe_output, filename))
        if not safe_path.startswith(safe_output + os.sep) and safe_path != safe_output:
            raise ValueError(f"Path traversal detected in filename: {filename!r}")

        path = safe_path

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                file_content.strip()
            )
