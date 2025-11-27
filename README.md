# Expense Tracker TUI

A production-grade Text User Interface (TUI) expense tracker application built with Python and Textual.

![Python](https://img.shields.io/badge/Python-3.13+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## Features

- **Modern TUI Interface**: Beautiful terminal-based UI using Textual framework
- **Interactive Charts**: Real-time bar chart visualization of expenses by category using textual-plotext
- **SQLite Database**: Persistent storage with proper transaction handling
- **Data Validation**: Pydantic models ensure data integrity
- **Decimal Precision**: All currency calculations use `decimal.Decimal` for accuracy
- **MVC Architecture**: Clean separation of concerns for maintainability
- **Keyboard Shortcuts**: Fast navigation with intuitive hotkeys

## Screenshots

The application features:

- A bar chart showing expenses by category at the top
- A data table listing all expenses with ID, title, amount, category, and date
- A total expenses display
- Modal dialogs for adding and deleting expenses

## Installation

### Prerequisites

- Python 3.13 or higher
- [uv](https://github.com/astral-sh/uv) package manager (recommended)

### Setup

1. Clone the repository:

   ```bash
   git clone <repository-url>
   cd Exprense-tracker
   ```

2. Install dependencies using uv:
   ```bash
   uv sync
   ```

## Usage

Run the application:

```bash
uv run python main.py
```

### Keyboard Shortcuts

| Key      | Action                    |
| -------- | ------------------------- |
| `A`      | Add a new expense         |
| `D`      | Delete selected expense   |
| `R`      | Refresh data              |
| `Q`      | Quit application          |
| `↑/↓`    | Navigate through expenses |
| `Escape` | Close modal dialogs       |

### Adding an Expense

1. Press `A` to open the Add Expense modal
2. Enter the expense title
3. Enter the amount (supports decimal values)
4. Select a category from the dropdown
5. Press "Save" or `Enter` to confirm

### Deleting an Expense

1. Use arrow keys to select an expense in the table
2. Press `D` to delete
3. Confirm deletion in the popup dialog

## Categories

The application comes with predefined categories:

- Food & Dining
- Transportation
- Shopping
- Entertainment
- Bills & Utilities
- Healthcare
- Education
- Travel
- Personal Care
- Other

## Architecture

The application follows the **Model-View-Controller (MVC)** pattern:

### Model Layer

- `Expense`: Pydantic model for expense data validation
- Uses `decimal.Decimal` for precise currency calculations

### Controller Layer

- `DatabaseManager`: Handles all SQLite operations with context managers
- Safe transaction handling with automatic rollback on errors
- WAL mode enabled for better concurrency

### View Layer

- `ExpenseTrackerApp`: Main Textual application
- `ExpenseChart`: Bar chart widget for category visualization
- `AddExpenseModal`: Modal form for adding expenses
- `ConfirmDeleteModal`: Confirmation dialog for deletions
- `TotalDisplay`: Widget showing total expenses

## Database

The application uses SQLite for persistent storage. The database file (`expenses.db`) is created automatically in the project directory.

### Schema

```sql
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    amount TEXT NOT NULL,  -- Stored as text to preserve Decimal precision
    category TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Dependencies

- **textual**: TUI framework
- **textual-plotext**: Chart plotting in terminal
- **pydantic**: Data validation
- **rich**: Terminal formatting (used by Textual)

## Development

### Project Structure

```
Exprense-tracker/
├── main.py           # Main application (single-file)
├── pyproject.toml    # Project configuration
├── uv.lock           # Dependency lock file
├── README.md         # This file
└── expenses.db       # SQLite database (created on first run)
```

### Running Tests

```bash
uv run python -m pytest
```

## Error Handling

The application gracefully handles:

- Database lock errors (30-second timeout)
- Invalid input validation
- Missing or corrupted database (auto-recreates)
- Network and I/O errors

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Acknowledgments

- [Textual](https://textual.textualize.io/) - TUI framework
- [Pydantic](https://docs.pydantic.dev/) - Data validation
- [Plotext](https://github.com/piccolomo/plotext) - Terminal plotting
