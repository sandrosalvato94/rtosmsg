# rtosmsg

C code generator for messages exchanged through FreeRTOS queues.

## Status

Early development: the project structure is in place, the generator is not
implemented yet.

## Development setup

Requires Git, used by pip to install the `pycframe` dependency, and Python 3.11 or
later; development uses Python 3.13. On Windows, from the root of the repository:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Install the package and run the tests:

```powershell
.venv\Scripts\python scripts\run_tests.py
```

## Documentation

- [Workflow](docs/workflow.md): working rules of the project.
- [Decisions](docs/decisions.md): log of the decisions taken and still open.

## License

[MIT](LICENSE)
