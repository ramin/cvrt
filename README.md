# cvrt

Recursive video conversion CLI for `.avi`, `.wmv`, `.mkv`, and `.mvk` files.

## Usage

Run from inside this project directory:

```bash
uv run cvrt --source ../folder --workers 2
```

Preview without converting:

```bash
uv run cvrt --source ../folder --dry-run
```

## Tests

Run tests with:

```bash
uv run --group dev pytest
```
