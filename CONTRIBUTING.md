# Contributing Guidelines

Guidelines for contributing code, detection rules, and bug fixes to the AI SOC Platform.

---

## Local Development Workflow

1. Create a dedicated feature branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Configure the Python backend:
   ```bash
   pip install -r requirements.txt
   uvicorn backend.main:app --reload --port 8000
   ```

3. Configure the React frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

---

## Validation & Testing

All pull requests must pass the automated test suites prior to review:

1. **Backend Tests**:
   ```bash
   python -m unittest backend/tests/test_pipeline.py
   ```

2. **Frontend Type Checking & Build**:
   ```bash
   cd frontend
   npm run build
   ```

---

## Commit Guidelines

Follow standard conventional commit messages:

- `feat(scope): concise description of feature`
- `fix(scope): concise description of bugfix`
- `refactor(scope): internal logic optimization`
- `docs(scope): documentation updates`
- `test(scope): addition or update of automated tests`

---

## Pull Request Submission

1. Push your branch to the remote repository.
2. Open a Pull Request on GitHub against `main`.
3. Complete the checklist in `.github/pull_request_template.md`.
