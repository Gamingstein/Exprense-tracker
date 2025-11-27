"""
Production-Grade TUI Expense Tracker Application
=================================================
A fully-featured expense tracker using Textual TUI framework with MVC architecture.

Features:
- SQLite database for persistent storage
- Pydantic models for data validation
- Decimal precision for currency calculations
- Interactive charts showing expenses by category
- Modal forms for adding expenses
- Keyboard shortcuts for all actions
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Generator, Optional

from pydantic import BaseModel, Field, field_validator
from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen, Screen
from textual.widgets import (
    Button,
    DataTable,
    Footer,
    Header,
    Input,
    Label,
    Select,
    Static,
)
from textual_plotext import PlotextPlot

# =============================================================================
# MODEL LAYER - Pydantic Models
# =============================================================================


class Expense(BaseModel):
    """Pydantic model representing an expense entry."""

    id: Optional[int] = None
    title: str = Field(..., min_length=1, max_length=100)
    amount: Decimal = Field(..., gt=Decimal("0"))
    category: str = Field(..., min_length=1, max_length=50)
    created_at: datetime = Field(default_factory=datetime.now)

    @field_validator("amount", mode="before")
    @classmethod
    def parse_amount(cls, v: str | Decimal | float | int) -> Decimal:
        """Convert various numeric types to Decimal."""
        if isinstance(v, Decimal):
            return v
        try:
            return Decimal(str(v))
        except InvalidOperation as e:
            raise ValueError(f"Invalid amount: {v}") from e

    @field_validator("title", "category", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        """Strip whitespace from string fields."""
        if isinstance(v, str):
            return v.strip()
        return v

    class Config:
        """Pydantic configuration."""

        str_strip_whitespace = True


# =============================================================================
# CONTROLLER LAYER - Database Manager
# =============================================================================


class DatabaseManager:
    """
    Handles all SQLite database operations with proper connection management.
    Uses context managers for safe transaction handling.
    """

    def __init__(self, db_path: str = "expenses.db") -> None:
        """Initialize the database manager."""
        self.db_path = Path(db_path)
        self._init_database()

    @contextmanager
    def _get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """Context manager for safe database connections."""
        conn: Optional[sqlite3.Connection] = None
        try:
            conn = sqlite3.connect(
                self.db_path,
                timeout=30.0,
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES,
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            yield conn
        except sqlite3.OperationalError as e:
            if conn:
                conn.rollback()
            raise DatabaseError(f"Database operation failed: {e}") from e
        finally:
            if conn:
                conn.close()

    def _init_database(self) -> None:
        """Initialize the database schema."""
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    amount TEXT NOT NULL,
                    category TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_expenses_category
                ON expenses(category)
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_expenses_created_at
                ON expenses(created_at)
                """
            )
            conn.commit()

    def add_expense(self, expense: Expense) -> Expense:
        """Add a new expense to the database."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO expenses (title, amount, category, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    expense.title,
                    str(expense.amount),
                    expense.category,
                    expense.created_at,
                ),
            )
            conn.commit()
            expense.id = cursor.lastrowid
        return expense

    def get_all_expenses(self) -> list[Expense]:
        """Retrieve all expenses from the database."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, title, amount, category, created_at
                FROM expenses
                ORDER BY created_at DESC
                """
            )
            rows = cursor.fetchall()

        expenses = []
        for row in rows:
            expenses.append(
                Expense(
                    id=row["id"],
                    title=row["title"],
                    amount=Decimal(row["amount"]),
                    category=row["category"],
                    created_at=datetime.fromisoformat(str(row["created_at"])),
                )
            )
        return expenses

    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM expenses WHERE id = ?",
                (expense_id,),
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_expenses_by_category(self) -> dict[str, Decimal]:
        """Get total expenses grouped by category."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT category, SUM(CAST(amount AS REAL)) as total
                FROM expenses
                GROUP BY category
                ORDER BY total DESC
                """
            )
            rows = cursor.fetchall()

        return {row["category"]: Decimal(str(row["total"])) for row in rows}

    def get_total_expenses(self) -> Decimal:
        """Get the total of all expenses."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT COALESCE(SUM(CAST(amount AS REAL)), 0) as total FROM expenses"
            )
            row = cursor.fetchone()
        return Decimal(str(row["total"])) if row else Decimal("0")


class DatabaseError(Exception):
    """Custom exception for database errors."""

    pass


# =============================================================================
# VIEW LAYER - Textual Widgets and Screens
# =============================================================================

# ASCII Art Logo
SPLASH_LOGO = """
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║   ███████╗██╗  ██╗██████╗ ███████╗███╗   ██╗███████╗███████╗      ║
║   ██╔════╝╚██╗██╔╝██╔══██╗██╔════╝████╗  ██║██╔════╝██╔════╝      ║
║   █████╗   ╚███╔╝ ██████╔╝█████╗  ██╔██╗ ██║███████╗█████╗        ║
║   ██╔══╝   ██╔██╗ ██╔═══╝ ██╔══╝  ██║╚██╗██║╚════██║██╔══╝        ║
║   ███████╗██╔╝ ██╗██║     ███████╗██║ ╚████║███████║███████╗      ║
║   ╚══════╝╚═╝  ╚═╝╚═╝     ╚══════╝╚═╝  ╚═══╝╚══════╝╚══════╝      ║
║                                                                   ║
║            ████████╗██████╗  █████╗  ██████╗██╗  ██╗███████╗██████╗║
║            ╚══██╔══╝██╔══██╗██╔══██╗██╔════╝██║ ██╔╝██╔════╝██╔══██╗
║               ██║   ██████╔╝███████║██║     █████╔╝ █████╗  ██████╔╝║
║               ██║   ██╔══██╗██╔══██║██║     ██╔═██╗ ██╔══╝  ██╔══██╗║
║               ██║   ██║  ██║██║  ██║╚██████╗██║  ██╗███████╗██║  ██║║
║               ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝║
║                                                                   ║
║                     Created by Gamingstein                        ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
"""

# Default categories for expenses
DEFAULT_CATEGORIES = [
    "Food & Dining",
    "Transportation",
    "Shopping",
    "Entertainment",
    "Bills & Utilities",
    "Healthcare",
    "Education",
    "Travel",
    "Personal Care",
    "Other",
]


class SplashScreen(Screen):
    """Splash screen displayed on application startup."""

    CSS = """
    SplashScreen {
        background: #1a1a2e;
        align: center middle;
    }

    #splash-container {
        width: 100%;
        height: 100%;
        align: center middle;
        content-align: center middle;
    }

    #splash-content {
        width: auto;
        height: auto;
        content-align: center middle;
    }

    #splash-logo {
        color: #00d9ff;
        text-align: center;
        width: 100%;
    }

    #splash-subtitle {
        text-align: center;
        color: #e94560;
        padding-top: 1;
        width: 100%;
    }

    #splash-hint {
        text-align: center;
        color: #00ff88;
        padding-top: 2;
        text-style: bold;
        width: 100%;
    }
    """

    BINDINGS = [
        Binding("enter", "continue", "Continue"),
        Binding("space", "continue", "Continue"),
        Binding("escape", "continue", "Continue"),
    ]

    def compose(self) -> ComposeResult:
        """Compose the splash screen."""
        with Container(id="splash-container"):
            with Vertical(id="splash-content"):
                yield Static(SPLASH_LOGO, id="splash-logo")
                yield Static(
                    "A Production-Grade TUI Expense Tracker",
                    id="splash-subtitle",
                )
                yield Static(
                    "Press ENTER to continue...",
                    id="splash-hint",
                )

    def action_continue(self) -> None:
        """Dismiss splash screen and show main app."""
        self.app.pop_screen()

    def on_click(self) -> None:
        """Allow clicking anywhere to dismiss."""
        self.action_continue()


class ExpenseChart(PlotextPlot):
    """A bar chart widget showing expenses by category."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._data: dict[str, Decimal] = {}

    def update_data(self, data: dict[str, Decimal]) -> None:
        """Update the chart with new data."""
        self._data = data
        self.refresh()

    def on_mount(self) -> None:
        """Called when widget is mounted."""
        self._draw_chart()

    def on_resize(self) -> None:
        """Called when widget is resized."""
        self._draw_chart()

    def _draw_chart(self) -> None:
        """Draw the bar chart."""
        plt = self.plt
        plt.clear_figure()
        plt.theme("dark")

        if not self._data:
            plt.title("No expenses recorded yet")
            self.refresh()
            return

        categories = list(self._data.keys())
        values = [float(v) for v in self._data.values()]

        # Truncate long category names for display
        display_categories = [
            cat[:12] + "..." if len(cat) > 15 else cat for cat in categories
        ]

        plt.bar(display_categories, values, color="cyan")
        plt.title("Expenses by Category")
        plt.ylabel("Amount (₹)")
        self.refresh()


class AddExpenseModal(ModalScreen[Optional[Expense]]):
    """Modal screen for adding a new expense."""

    CSS = """
    AddExpenseModal {
        align: center middle;
    }

    #dialog {
        width: 60;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }

    #dialog-title {
        text-align: center;
        text-style: bold;
        width: 100%;
        padding-bottom: 1;
        color: $text;
    }

    .form-row {
        height: auto;
        margin-bottom: 1;
    }

    .form-label {
        width: 100%;
        padding-bottom: 0;
        color: $text-muted;
    }

    Input {
        width: 100%;
    }

    Select {
        width: 100%;
    }

    #button-row {
        width: 100%;
        height: auto;
        align: center middle;
        padding-top: 1;
    }

    #button-row Button {
        margin: 0 1;
    }

    #error-label {
        color: $error;
        text-align: center;
        width: 100%;
        height: auto;
        min-height: 1;
    }
    """

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def compose(self) -> ComposeResult:
        """Compose the modal dialog."""
        with Container(id="dialog"):
            yield Label("Add New Expense", id="dialog-title")

            with Vertical(classes="form-row"):
                yield Label("Title:", classes="form-label")
                yield Input(placeholder="e.g., Grocery shopping", id="title-input")

            with Vertical(classes="form-row"):
                yield Label("Amount (₹):", classes="form-label")
                yield Input(placeholder="e.g., 150.50", id="amount-input")

            with Vertical(classes="form-row"):
                yield Label("Category:", classes="form-label")
                yield Select(
                    [(cat, cat) for cat in DEFAULT_CATEGORIES],
                    prompt="Select a category",
                    id="category-select",
                )

            yield Label("", id="error-label")

            with Horizontal(id="button-row"):
                yield Button("Save", variant="primary", id="save-btn")
                yield Button("Cancel", variant="default", id="cancel-btn")

    def action_cancel(self) -> None:
        """Handle escape key."""
        self.dismiss(None)

    @on(Button.Pressed, "#cancel-btn")
    def handle_cancel(self) -> None:
        """Handle cancel button press."""
        self.dismiss(None)

    @on(Button.Pressed, "#save-btn")
    def handle_save(self) -> None:
        """Handle save button press."""
        title_input = self.query_one("#title-input", Input)
        amount_input = self.query_one("#amount-input", Input)
        category_select = self.query_one("#category-select", Select)
        error_label = self.query_one("#error-label", Label)

        title = title_input.value.strip()
        amount_str = amount_input.value.strip()
        category = category_select.value

        # Validation
        if not title:
            error_label.update("Please enter a title")
            title_input.focus()
            return

        if not amount_str:
            error_label.update("Please enter an amount")
            amount_input.focus()
            return

        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                error_label.update("Amount must be greater than 0")
                amount_input.focus()
                return
        except InvalidOperation:
            error_label.update("Invalid amount format")
            amount_input.focus()
            return

        if category == Select.BLANK:
            error_label.update("Please select a category")
            category_select.focus()
            return

        try:
            expense = Expense(
                title=title,
                amount=amount,
                category=str(category),
            )
            self.dismiss(expense)
        except Exception as e:
            error_label.update(f"Error: {e}")


class ConfirmDeleteModal(ModalScreen[bool]):
    """Modal screen for confirming expense deletion."""

    CSS = """
    ConfirmDeleteModal {
        align: center middle;
    }

    #confirm-dialog {
        width: 50;
        height: auto;
        border: thick $error;
        background: $surface;
        padding: 1 2;
    }

    #confirm-title {
        text-align: center;
        text-style: bold;
        width: 100%;
        padding-bottom: 1;
        color: $error;
    }

    #confirm-message {
        text-align: center;
        width: 100%;
        padding-bottom: 1;
    }

    #confirm-button-row {
        width: 100%;
        height: auto;
        align: center middle;
        padding-top: 1;
    }

    #confirm-button-row Button {
        margin: 0 1;
    }
    """

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(self, expense_title: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self.expense_title = expense_title

    def compose(self) -> ComposeResult:
        """Compose the confirmation dialog."""
        with Container(id="confirm-dialog"):
            yield Label("Confirm Deletion", id="confirm-title")
            yield Label(
                f'Delete "{self.expense_title}"?',
                id="confirm-message",
            )
            with Horizontal(id="confirm-button-row"):
                yield Button("Delete", variant="error", id="confirm-delete-btn")
                yield Button("Cancel", variant="default", id="confirm-cancel-btn")

    def action_cancel(self) -> None:
        """Handle escape key."""
        self.dismiss(False)

    @on(Button.Pressed, "#confirm-cancel-btn")
    def handle_cancel(self) -> None:
        """Handle cancel button."""
        self.dismiss(False)

    @on(Button.Pressed, "#confirm-delete-btn")
    def handle_delete(self) -> None:
        """Handle delete button."""
        self.dismiss(True)


class TotalDisplay(Static):
    """Widget displaying the total expenses."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._total = Decimal("0")

    def update_total(self, total: Decimal) -> None:
        """Update the displayed total."""
        self._total = total
        self.update(f"Total Expenses: ₹{total:,.2f}")


# =============================================================================
# MAIN APPLICATION
# =============================================================================


class ExpenseTrackerApp(App):
    """Main TUI Application for Expense Tracking."""

    CSS = """
    Screen {
        background: $background;
    }

    #main-container {
        width: 100%;
        height: 100%;
    }

    #chart-container {
        height: 15;
        width: 100%;
        border: solid $primary;
        margin: 1;
    }

    #table-container {
        height: 1fr;
        width: 100%;
        border: solid $primary;
        margin: 1;
    }

    #stats-bar {
        height: 3;
        width: 100%;
        padding: 1;
        background: $surface;
        margin: 0 1;
    }

    TotalDisplay {
        text-align: center;
        text-style: bold;
        color: $success;
    }

    DataTable {
        height: 100%;
    }

    #no-data-label {
        width: 100%;
        height: 100%;
        content-align: center middle;
        color: $text-muted;
    }
    """

    TITLE = "Expense Tracker"
    SUB_TITLE = "Track your expenses with ease"

    BINDINGS = [
        Binding("a", "add_expense", "Add Expense"),
        Binding("d", "delete_expense", "Delete Selected"),
        Binding("r", "refresh", "Refresh"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.db = DatabaseManager()
        self._selected_expense_id: Optional[int] = None

    def compose(self) -> ComposeResult:
        """Compose the main application layout."""
        yield Header()

        with Container(id="main-container"):
            with Container(id="chart-container"):
                yield ExpenseChart(id="expense-chart")

            with Container(id="stats-bar"):
                yield TotalDisplay(id="total-display")

            with Container(id="table-container"):
                yield DataTable(id="expense-table")

        yield Footer()

    def on_mount(self) -> None:
        """Called when app is mounted."""
        # Show splash screen first
        self.push_screen(SplashScreen())

        table = self.query_one("#expense-table", DataTable)
        table.cursor_type = "row"
        table.zebra_stripes = True

        # Add columns
        table.add_column("ID", key="id", width=6)
        table.add_column("Title", key="title", width=25)
        table.add_column("Amount (₹)", key="amount", width=15)
        table.add_column("Category", key="category", width=20)
        table.add_column("Date", key="date", width=20)

        self._refresh_data()

    def _refresh_data(self) -> None:
        """Refresh all data from the database."""
        try:
            # Refresh table
            table = self.query_one("#expense-table", DataTable)
            table.clear()

            expenses = self.db.get_all_expenses()
            for expense in expenses:
                table.add_row(
                    str(expense.id),
                    expense.title,
                    f"₹{expense.amount:,.2f}",
                    expense.category,
                    expense.created_at.strftime("%Y-%m-%d %H:%M"),
                    key=str(expense.id),
                )

            # Refresh chart
            chart = self.query_one("#expense-chart", ExpenseChart)
            category_data = self.db.get_expenses_by_category()
            chart.update_data(category_data)
            chart._draw_chart()

            # Refresh total
            total_display = self.query_one("#total-display", TotalDisplay)
            total = self.db.get_total_expenses()
            total_display.update_total(total)

        except DatabaseError as e:
            self.notify(f"Database error: {e}", severity="error", timeout=5)
        except Exception as e:
            self.notify(f"Error refreshing data: {e}", severity="error", timeout=5)

    def action_add_expense(self) -> None:
        """Open the add expense modal."""

        def handle_result(expense: Optional[Expense]) -> None:
            if expense:
                try:
                    self.db.add_expense(expense)
                    self._refresh_data()
                    self.notify(
                        f"Added: {expense.title} (₹{expense.amount:,.2f})",
                        severity="information",
                    )
                except DatabaseError as e:
                    self.notify(f"Failed to add expense: {e}", severity="error")
                except Exception as e:
                    self.notify(f"Error: {e}", severity="error")

        self.push_screen(AddExpenseModal(), handle_result)

    def action_delete_expense(self) -> None:
        """Delete the selected expense."""
        table = self.query_one("#expense-table", DataTable)

        if table.row_count == 0:
            self.notify("No expenses to delete", severity="warning")
            return

        try:
            row_key, _ = table.coordinate_to_cell_key(table.cursor_coordinate)
            expense_id = int(str(row_key.value))

            # Get expense title for confirmation
            row_index = table.cursor_coordinate.row
            title_cell = table.get_cell_at((row_index, 1))

            def handle_confirm(confirmed: bool) -> None:
                if confirmed:
                    try:
                        if self.db.delete_expense(expense_id):
                            self._refresh_data()
                            self.notify("Expense deleted", severity="information")
                        else:
                            self.notify("Expense not found", severity="warning")
                    except DatabaseError as e:
                        self.notify(f"Failed to delete: {e}", severity="error")

            self.push_screen(ConfirmDeleteModal(str(title_cell)), handle_confirm)

        except Exception as e:
            self.notify(f"Error selecting expense: {e}", severity="error")

    def action_refresh(self) -> None:
        """Manually refresh the data."""
        self._refresh_data()
        self.notify("Data refreshed", severity="information")

    @on(DataTable.RowSelected)
    def on_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle row selection in the data table."""
        if event.row_key:
            self._selected_expense_id = int(str(event.row_key.value))


def run_app() -> None:
    """Entry point for running the application."""
    app = ExpenseTrackerApp()
    app.run()


if __name__ == "__main__":
    run_app()
