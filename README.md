<div align="center">

# 💰 Expense Tracker TUI

### A Production-Grade Terminal User Interface for Personal Finance Management

[![Python](https://img.shields.io/badge/Python-3.13+-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Textual](https://img.shields.io/badge/Textual-TUI_Framework-00ff88?style=for-the-badge)](https://textual.textualize.io/)
[![Pydantic](https://img.shields.io/badge/Pydantic-V2-e92063?style=for-the-badge)](https://docs.pydantic.dev/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003b57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

_Track your expenses with precision, visualize spending patterns, and take control of your finances — all from your terminal._

**Created by [Gamingstein](https://github.com/Gamingstein)**

---

[Features](#-features) •
[Installation](#-installation) •
[Usage](#-usage) •
[Architecture](#-architecture) •
[API Reference](#-api-reference) •
[Contributing](#-contributing)

</div>

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🖥️ Modern TUI Interface

Beautiful, responsive terminal UI built with Textual framework featuring real-time updates and smooth interactions.

### 📊 Interactive Visualizations

Live bar charts showing expense distribution by category using textual-plotext integration.

### 🔒 Data Integrity

Pydantic V2 models ensure strict data validation with comprehensive type checking.

</td>
<td width="50%">

### 💾 Reliable Storage

SQLite database with WAL mode, automatic migrations, and safe transaction handling.

### 🎯 Decimal Precision

All monetary calculations use `decimal.Decimal` — never floating-point — ensuring accurate financial data.

### ⌨️ Keyboard-First Design

Intuitive hotkeys for all operations. No mouse required.

</td>
</tr>
</table>

---

## 📦 Installation

### Prerequisites

| Requirement | Version | Description                               |
| ----------- | ------- | ----------------------------------------- |
| Python      | 3.13+   | Core runtime                              |
| uv          | Latest  | Fast Python package manager (recommended) |

### Quick Start

```bash
# Clone the repository
git clone https://github.com/Gamingstein/Exprense-tracker.git
cd Exprense-tracker

# Install dependencies with uv
uv sync

# Run the application
uv run python main.py
```

### Alternative: pip Installation

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install pydantic textual textual-plotext rich

# Run
python main.py
```

---

## 🚀 Usage

### Launching the Application

```bash
uv run python main.py
```

On first launch, you'll see a splash screen. Press any key to continue to the main dashboard.

### Keyboard Shortcuts

|            Key            | Action                  | Context   |
| :-----------------------: | ----------------------- | --------- |
|       <kbd>A</kbd>        | Add new expense         | Dashboard |
|       <kbd>D</kbd>        | Delete selected expense | Dashboard |
|       <kbd>R</kbd>        | Refresh data            | Dashboard |
|       <kbd>Q</kbd>        | Quit application        | Global    |
| <kbd>↑</kbd> <kbd>↓</kbd> | Navigate expenses       | Dashboard |
|     <kbd>Enter</kbd>      | Confirm action          | Modals    |
|     <kbd>Escape</kbd>     | Cancel/Close            | Modals    |

### Adding an Expense

1. Press <kbd>A</kbd> to open the expense form
2. Fill in the details:
   - **Title**: Description of the expense (1-100 characters)
   - **Amount**: Positive decimal value in ₹
   - **Category**: Select from predefined categories
3. Press **Save** or <kbd>Enter</kbd> to confirm

### Deleting an Expense

1. Navigate to the expense using arrow keys
2. Press <kbd>D</kbd> to initiate deletion
3. Confirm in the deletion dialog

### Available Categories

| Category             | Use Case                        |
| -------------------- | ------------------------------- |
| 🍔 Food & Dining     | Restaurants, groceries, takeout |
| 🚗 Transportation    | Fuel, public transit, rideshare |
| 🛒 Shopping          | Retail purchases, online orders |
| 🎬 Entertainment     | Movies, games, subscriptions    |
| 💡 Bills & Utilities | Electricity, water, internet    |
| 🏥 Healthcare        | Medical expenses, pharmacy      |
| 📚 Education         | Courses, books, supplies        |
| ✈️ Travel            | Flights, hotels, vacations      |
| 💅 Personal Care     | Grooming, wellness              |
| 📦 Other             | Miscellaneous expenses          |

---

## 🏗️ Architecture

The application follows the **Model-View-Controller (MVC)** architectural pattern for clean separation of concerns.

```
┌─────────────────────────────────────────────────────────────────┐
│                         VIEW LAYER                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ SplashScreen│  │ ExpenseChart│  │   ExpenseTrackerApp     │  │
│  └─────────────┘  └─────────────┘  │  ┌─────────────────────┐│  │
│                                    │  │ AddExpenseModal     ││  │
│  ┌─────────────┐  ┌─────────────┐  │  ├─────────────────────┤│  │
│  │TotalDisplay │  │  DataTable  │  │  │ConfirmDeleteModal   ││  │
│  └─────────────┘  └─────────────┘  │  └─────────────────────┘│  │
│                                    └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      CONTROLLER LAYER                           │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                   DatabaseManager                        │    │
│  │  • Connection pooling with context managers              │    │
│  │  • Safe transaction handling                             │    │
│  │  • WAL mode for concurrency                             │    │
│  │  • Automatic schema initialization                       │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        MODEL LAYER                              │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                     Expense                              │    │
│  │  • Pydantic BaseModel with ConfigDict                    │    │
│  │  • Decimal precision for amounts                         │    │
│  │  • Field validators for data integrity                   │    │
│  │  • Automatic type coercion                              │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      STORAGE LAYER                              │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                   SQLite Database                        │    │
│  │  • expenses.db (auto-created)                           │    │
│  │  • Indexed on category and created_at                   │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### Project Structure

```
Exprense-tracker/
├── main.py              # Single-file application (all MVC layers)
├── pyproject.toml       # Project metadata and dependencies
├── uv.lock              # Locked dependency versions
├── README.md            # Documentation (this file)
├── .gitignore           # Git ignore rules
├── .python-version      # Python version specification
└── expenses.db          # SQLite database (auto-generated)
```

---

## 📚 API Reference

### Model: `Expense`

```python
class Expense(BaseModel):
    id: Optional[int]           # Database primary key
    title: str                  # 1-100 characters
    amount: Decimal             # Positive decimal value
    category: str               # 1-50 characters
    created_at: datetime        # Auto-generated timestamp
```

### Controller: `DatabaseManager`

| Method                     | Parameters         | Returns              | Description                          |
| -------------------------- | ------------------ | -------------------- | ------------------------------------ |
| `add_expense`              | `expense: Expense` | `Expense`            | Insert new expense                   |
| `get_all_expenses`         | —                  | `list[Expense]`      | Retrieve all expenses (desc by date) |
| `delete_expense`           | `expense_id: int`  | `bool`               | Delete by ID                         |
| `get_expenses_by_category` | —                  | `dict[str, Decimal]` | Totals grouped by category           |
| `get_total_expenses`       | —                  | `Decimal`            | Sum of all expenses                  |

### Database Schema

```sql
CREATE TABLE expenses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    amount      TEXT NOT NULL,  -- Stored as TEXT for Decimal precision
    category    TEXT NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Performance indexes
CREATE INDEX idx_expenses_category ON expenses(category);
CREATE INDEX idx_expenses_created_at ON expenses(created_at);
```

---

## 🛡️ Error Handling

The application implements comprehensive error handling:

| Scenario          | Handling                                      |
| ----------------- | --------------------------------------------- |
| Database locked   | 30-second timeout with retry                  |
| Invalid input     | Pydantic validation with user feedback        |
| Missing database  | Auto-creation on first run                    |
| Corrupted data    | Graceful degradation with error notifications |
| Connection errors | Context manager cleanup with rollback         |

---

## 🔧 Configuration

### Environment Variables

| Variable | Default       | Description                                              |
| -------- | ------------- | -------------------------------------------------------- |
| —        | `expenses.db` | Database file location (hardcoded, customizable in code) |

### Customizing Categories

Edit the `DEFAULT_CATEGORIES` list in `main.py`:

```python
DEFAULT_CATEGORIES = [
    "Food & Dining",
    "Transportation",
    # Add your custom categories here
]
```

---

## 📈 Performance

- **Startup time**: < 1 second
- **Database operations**: Indexed queries with WAL mode
- **Memory footprint**: Minimal (terminal-based)
- **Concurrent access**: Supported via SQLite WAL mode

---

## 🧪 Development

### Running in Development Mode

```bash
# With live reload (requires textual-dev)
uv add textual-dev --dev
uv run textual run --dev main.py
```

### Code Quality Tools

```bash
# Type checking
uv run mypy main.py

# Linting
uv run ruff check main.py

# Formatting
uv run ruff format main.py
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Contribution Guidelines

- Follow PEP 8 style guidelines
- Add type hints to all functions
- Write descriptive commit messages
- Update documentation for new features

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

<table>
<tr>
<td align="center">
<a href="https://textual.textualize.io/">
<strong>Textual</strong><br/>
TUI Framework
</a>
</td>
<td align="center">
<a href="https://docs.pydantic.dev/">
<strong>Pydantic</strong><br/>
Data Validation
</a>
</td>
<td align="center">
<a href="https://github.com/piccolomo/plotext">
<strong>Plotext</strong><br/>
Terminal Plotting
</a>
</td>
<td align="center">
<a href="https://rich.readthedocs.io/">
<strong>Rich</strong><br/>
Terminal Formatting
</a>
</td>
</tr>
</table>

---

<div align="center">

**[⬆ Back to Top](#-expense-tracker-tui)**

Made with ❤️ by **Gamingstein**

</div>
