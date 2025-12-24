import os
import glob
import argparse

def update_version_in_toml_files(project_dir: str, version: str):
    """Find all pyproject.toml files and update the version field."""
    toml_files = glob.glob(os.path.join(project_dir, "**/pyproject.toml"), recursive=True)

    if not toml_files:
        print(f"No pyproject.toml files found in {project_dir}.")
        return

    for toml_file in toml_files:
        try:
            with open(toml_file, "r") as file:
                lines = file.readlines()

            updated_lines = []
            version_updated = False

            for line in lines:
                stripped_line = line.strip()
                if stripped_line.startswith("version") and "=" in stripped_line:
                    key, _ = stripped_line.split("=", 1)
                    updated_lines.append(f"{key.strip()} = \"{version}\"\n")
                    version_updated = True
                else:
                    updated_lines.append(line)

            if version_updated:
                with open(toml_file, "w") as file:
                    file.writelines(updated_lines)
                print(f"Updated version in: {toml_file}")
            else:
                print(f"No version field found in: {toml_file}")

        except OSError as e:
            print(f"Failed to update {toml_file}. Error: {e}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Update the version field in all pyproject.toml files in a directory.")
    parser.add_argument('project_dir', type=str, help="Path to the directory containing pyproject.toml files.")
    parser.add_argument('version', type=str, help="Version to set in the pyproject.toml files.")
    args = parser.parse_args()

    update_version_in_toml_files(args.project_dir, args.version)