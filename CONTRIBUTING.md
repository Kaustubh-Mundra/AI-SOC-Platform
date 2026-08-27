# 🤝 Contributing to AI SOC Platform

Thank you for your interest in contributing to the **AI SOC Platform**! We welcome bug fixes, architecture improvements, new detection rules, and UI enhancements.

---

## 🛠️ Development Workflow

1. **Fork & Branch**:
   - Create a feature branch from `main`:
     ```bash
     git checkout -b feature/your-feature-name
     # or for bugfixes:
     git checkout -b fix/your-bugfix-name
     ```

2. **Backend Setup**:
   ```bash
   pip install -r requirements.txt
   uvicorn backend.main:app --reload
   ```

3. **Frontend Setup**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

---

## 🧪 Testing Guidelines

Before committing your changes, always ensure that:
1. All automated backend unit tests pass:
   ```bash
   python -m unittest backend/tests/test_pipeline.py
   ```
2. The frontend compiles with zero TypeScript/lint errors:
   ```bash
   cd frontend
   npm run build
   ```

---

## 📝 Commit Convention

We follow conventional commit formatting:
* `feat(scope): add new capability` (e.g. `feat(detection): add SQLi rule`)
* `fix(scope): fix bug or edge-case` (e.g. `fix(auth): handle expired token`)
* `docs(scope): documentation updates` (e.g. `docs(api): add curl examples`)
* `refactor(scope): internal code refactor`

---

## 🚀 Submitting a Pull Request

1. Push your branch to GitHub:
   ```bash
   git push -u origin feature/your-feature-name
   ```
2. Open a Pull Request on GitHub. The repository includes a [PR template](.github/pull_request_template.md) which will guide you through outlining changes, verification steps, and security considerations.
