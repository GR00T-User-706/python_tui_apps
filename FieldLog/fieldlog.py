#!/usr/bin/env python3
"""
FieldLog
========

Offline Textual TUI for documenting incidents while keeping:

    - Direct observations
    - Unknown / undetermined information
    - Interpretations / hypotheses

strictly separated.

Designed for:
    - Termux / Android
    - Linux
    - Offline use

Application source:

FieldLog/
└── fieldlog.py

Runtime data (default):

~/.local/share/fieldlog/
├── incident_log.json
├── backups/
└── exports/

Set FIELDLOG_DATA_DIR to use a different writable data directory. Set FIELDLOG_LEGACY_DATA_DIR to select a one-time migration source.

Dependency:
    textual
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import (
    Button,
    DataTable,
    Footer,
    Header,
    Input,
    Label,
    Select,
    Static,
    TextArea,
)


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

APP_NAME = "FieldLog"
VERSION = "1.0.0"

# User data belongs outside the application installation directory.
# FIELDLOG_DATA_DIR can override the default; otherwise honor XDG_DATA_HOME.
LEGACY_DATA_DIR = Path(
    os.environ.get("FIELDLOG_LEGACY_DATA_DIR")
    or Path(__file__).resolve().parent / "data"
).expanduser()
_DEFAULT_DATA_HOME = Path(
    os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")
).expanduser()
DATA_DIR = Path(
    os.environ.get("FIELDLOG_DATA_DIR") or _DEFAULT_DATA_HOME / "fieldlog"
).expanduser()
DATA_FILE = DATA_DIR / "incident_log.json"
BACKUP_DIR = DATA_DIR / "backups"
EXPORT_DIR = DATA_DIR / "exports"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def now_date() -> str:
    """Return the current local date."""

    return datetime.now().strftime("%Y-%m-%d")


def now_time() -> str:
    """Return the current local time."""

    return datetime.now().strftime("%H:%M")


def split_lines(text: str) -> list[str]:
    """
    Convert TextArea content into a clean list.

    Each non-empty line becomes one record.
    """

    return [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]


def format_list(items: list[str]) -> str:
    """Format a list for display."""

    if not items:
        return "None recorded."

    return "\n".join(
        f"• {item}"
        for item in items
    )


# ============================================================
# DATABASE
# ============================================================

class Database:
    """Local JSON database manager."""

    def __init__(self) -> None:
        self.ensure_directories()
        self.data = self.load()

    @staticmethod
    def ensure_directories() -> None:
        """Create user data directories and preserve an existing checkout database."""

        if not DATA_DIR.exists():
            if LEGACY_DATA_DIR.is_dir() and LEGACY_DATA_DIR != DATA_DIR:
                DATA_DIR.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(LEGACY_DATA_DIR, DATA_DIR)
            else:
                DATA_DIR.mkdir(parents=True, exist_ok=True)

        BACKUP_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        EXPORT_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

    @staticmethod
    def empty_database() -> dict[str, Any]:
        """Create a new empty database structure."""

        return {
            "metadata": {
                "application": APP_NAME,
                "version": VERSION,
                "created": datetime.now().isoformat(),
                "last_modified": None,
            },

            "counters": {
                "incident": 0,
                "person": 0,
                "vehicle": 0,
                "evidence": 0,
            },

            "incidents": [],
            "people": [],
            "vehicles": [],
            "evidence": [],
        }

    def load(self) -> dict[str, Any]:
        """Load the JSON database."""

        if not DATA_FILE.exists():
            data = self.empty_database()

            self.data = data
            self.save()

            return data

        try:
            with DATA_FILE.open(
                "r",
                encoding="utf-8",
            ) as file:

                return json.load(file)

        except (
            json.JSONDecodeError,
            OSError,
        ):

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            corrupt_backup = (
                BACKUP_DIR /
                f"corrupt_database_{timestamp}.json"
            )

            if DATA_FILE.exists():

                shutil.copy2(
                    DATA_FILE,
                    corrupt_backup,
                )

            return self.empty_database()

    def backup(self) -> None:
        """Create a timestamped database backup."""

        if not DATA_FILE.exists():
            return

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        backup_path = (
            BACKUP_DIR /
            f"incident_log_{timestamp}.json"
        )

        shutil.copy2(
            DATA_FILE,
            backup_path,
        )

    def save(self) -> None:
        """Save database safely."""

        self.data["metadata"]["last_modified"] = (
            datetime.now().isoformat()
        )

        temporary_file = DATA_FILE.with_suffix(
            ".tmp"
        )

        if DATA_FILE.exists():
            self.backup()

        with temporary_file.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                self.data,
                file,
                indent=4,
                ensure_ascii=False,
            )

        temporary_file.replace(DATA_FILE)

    def generate_id(
        self,
        category: str,
    ) -> str:
        """Generate a unique entity ID."""

        self.data["counters"][category] += 1

        number = self.data["counters"][category]

        prefixes = {
            "incident": "INC",
            "person": "PER",
            "vehicle": "VEH",
            "evidence": "EVD",
        }

        return (
            f"{prefixes[category]}-"
            f"{number:04d}"
        )

    def export(self) -> Path:
        """Export a copy of the entire database."""

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        export_path = (
            EXPORT_DIR /
            f"fieldlog_export_{timestamp}.json"
        )

        with export_path.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                self.data,
                file,
                indent=4,
                ensure_ascii=False,
            )

        return export_path


# ============================================================
# DASHBOARD
# ============================================================

class DashboardScreen(Screen):

    BINDINGS = [
        Binding(
            "n",
            "new_incident",
            "New Incident",
        ),
        Binding(
            "q",
            "quit",
            "Quit",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with VerticalScroll(id="dashboard"):

            yield Static(
                "FIELDLOG",
                classes="title",
            )

            yield Static(
                (
                    "Offline observation and incident "
                    "documentation system.\n\n"
                    "Direct observations, unknown information, "
                    "and interpretations are stored separately."
                ),
                classes="description",
            )

            with Horizontal(classes="stats"):

                yield Static(
                    "",
                    id="incident-count",
                    classes="stat",
                )

                yield Static(
                    "",
                    id="person-count",
                    classes="stat",
                )

                yield Static(
                    "",
                    id="vehicle-count",
                    classes="stat",
                )

                yield Static(
                    "",
                    id="evidence-count",
                    classes="stat",
                )

            yield Button(
                "Create Incident",
                id="new-incident",
                variant="primary",
            )

            yield Button(
                "View Incidents",
                id="view-incidents",
            )

            yield Button(
                "People",
                id="view-people",
            )

            yield Button(
                "Vehicles",
                id="view-vehicles",
            )

            yield Button(
                "Evidence",
                id="view-evidence",
            )

            yield Button(
                "Search Database",
                id="search",
            )

            yield Button(
                "Export Database",
                id="export",
            )

            yield Static(
                "",
                id="status-message",
                classes="status",
            )

        yield Footer()

    def on_mount(self) -> None:
        self.refresh_counts()

    def on_screen_resume(self) -> None:
        self.refresh_counts()

    def refresh_counts(self) -> None:

        db = self.app.database.data

        self.query_one(
            "#incident-count",
            Static,
        ).update(
            f"INCIDENTS\n{len(db['incidents'])}"
        )

        self.query_one(
            "#person-count",
            Static,
        ).update(
            f"PEOPLE\n{len(db['people'])}"
        )

        self.query_one(
            "#vehicle-count",
            Static,
        ).update(
            f"VEHICLES\n{len(db['vehicles'])}"
        )

        self.query_one(
            "#evidence-count",
            Static,
        ).update(
            f"EVIDENCE\n{len(db['evidence'])}"
        )

    def action_new_incident(self) -> None:
        self.app.push_screen(
            IncidentFormScreen()
        )

    def action_quit(self) -> None:
        self.app.exit()

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        button_id = event.button.id

        if button_id == "new-incident":

            self.app.push_screen(
                IncidentFormScreen()
            )

        elif button_id == "view-incidents":

            self.app.push_screen(
                IncidentListScreen()
            )

        elif button_id == "view-people":

            self.app.push_screen(
                PeopleScreen()
            )

        elif button_id == "view-vehicles":

            self.app.push_screen(
                VehiclesScreen()
            )

        elif button_id == "view-evidence":

            self.app.push_screen(
                EvidenceScreen()
            )

        elif button_id == "search":

            self.app.push_screen(
                SearchScreen()
            )

        elif button_id == "export":

            path = self.app.database.export()

            self.query_one(
                "#status-message",
                Static,
            ).update(
                f"Export created:\n{path}"
            )


# ============================================================
# INCIDENT FORM
# ============================================================

class IncidentFormScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
        Binding(
            "ctrl+s",
            "save",
            "Save",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with VerticalScroll(id="incident-form"):

            yield Static(
                "CREATE INCIDENT RECORD",
                classes="title",
            )

            yield Label("Date")

            yield Input(
                value=now_date(),
                id="incident-date",
            )

            yield Label("Time")

            yield Input(
                value=now_time(),
                id="incident-time",
            )

            yield Label("General Location")

            yield Input(
                placeholder="Store, park, street, etc.",
                id="incident-location",
            )

            yield Label(
                "Specific Location / Area"
            )

            yield Input(
                placeholder=(
                    "Aisle, parking area, "
                    "intersection..."
                ),
                id="incident-specific-location",
            )

            yield Static(
                "DIRECT OBSERVATIONS",
                classes="section-title",
            )

            yield Static(
                (
                    "Enter only things directly observed. "
                    "Do not enter conclusions here."
                ),
                classes="help-text",
            )

            yield TextArea(
                id="direct-observations",
            )

            yield Static(
                "UNKNOWN / NOT DETERMINED",
                classes="section-title",
            )

            yield TextArea(
                id="unknowns",
            )

            yield Static(
                "INTERPRETATIONS / HYPOTHESES",
                classes="section-title",
            )

            yield Static(
                (
                    "Possible explanations only. "
                    "These are not automatically "
                    "treated as facts."
                ),
                classes="help-text",
            )

            yield TextArea(
                id="hypotheses",
            )

            yield Label(
                "Confidence in direct observations"
            )

            yield Select(
                [
                    ("High", "High"),
                    ("Moderate", "Moderate"),
                    ("Low", "Low"),
                ],
                value="High",
                id="confidence",
            )

            yield Label(
                "Witnesses / Possible Witnesses"
            )

            yield TextArea(
                id="witnesses",
            )

            with Horizontal(classes="buttons"):

                yield Button(
                    "SAVE INCIDENT",
                    id="save-incident",
                    variant="success",
                )

                yield Button(
                    "CANCEL",
                    id="cancel",
                    variant="error",
                )

            yield Static(
                "",
                id="form-status",
                classes="status",
            )

        yield Footer()

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_save(self) -> None:
        self.save_incident()

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id == "save-incident":

            self.save_incident()

        elif event.button.id == "cancel":

            self.app.pop_screen()

    def save_incident(self) -> None:

        location = self.query_one(
            "#incident-location",
            Input,
        ).value.strip()

        if not location:

            self.query_one(
                "#form-status",
                Static,
            ).update(
                "ERROR: General location is required."
            )

            return

        db = self.app.database

        incident_id = db.generate_id(
            "incident"
        )

        incident = {

            "id": incident_id,

            "date": self.query_one(
                "#incident-date",
                Input,
            ).value.strip(),

            "time": self.query_one(
                "#incident-time",
                Input,
            ).value.strip(),

            "location": {

                "general": location,

                "specific": self.query_one(
                    "#incident-specific-location",
                    Input,
                ).value.strip(),
            },

            "direct_observations": split_lines(
                self.query_one(
                    "#direct-observations",
                    TextArea,
                ).text
            ),

            "unknowns": split_lines(
                self.query_one(
                    "#unknowns",
                    TextArea,
                ).text
            ),

            "interpretations_hypotheses": split_lines(
                self.query_one(
                    "#hypotheses",
                    TextArea,
                ).text
            ),

            "observation_confidence":
                self.query_one(
                    "#confidence",
                    Select,
                ).value,

            "witnesses": split_lines(
                self.query_one(
                    "#witnesses",
                    TextArea,
                ).text
            ),

            "linked_people": [],
            "linked_vehicles": [],
            "linked_evidence": [],

            "created":
                datetime.now().isoformat(),

            "last_modified":
                datetime.now().isoformat(),
        }

        db.data["incidents"].append(
            incident
        )

        db.save()

        self.query_one(
            "#form-status",
            Static,
        ).update(
            f"Saved successfully: {incident_id}"
        )


# ============================================================
# INCIDENT LIST
# ============================================================

class IncidentListScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with Vertical():

            yield Static(
                "INCIDENT RECORDS",
                classes="title",
            )

            yield DataTable(
                id="incident-table"
            )

            yield Static(
                (
                    "Select a record to view it."
                ),
                classes="help-text",
            )

        yield Footer()

    def on_mount(self) -> None:

        table = self.query_one(
            "#incident-table",
            DataTable,
        )

        table.add_columns(
            "ID",
            "Date",
            "Time",
            "Location",
        )

        self.refresh_table()

    def refresh_table(self) -> None:

        table = self.query_one(
            "#incident-table",
            DataTable,
        )

        table.clear()

        for incident in self.app.database.data[
            "incidents"
        ]:

            table.add_row(
                incident["id"],
                incident["date"],
                incident["time"],
                incident["location"]["general"],
                key=incident["id"],
            )

    def action_back(self) -> None:
        self.app.pop_screen()

    def on_data_table_row_selected(
        self,
        event: DataTable.RowSelected,
    ) -> None:

        incident_id = str(
            event.row_key.value
        )

        self.app.push_screen(
            IncidentDetailScreen(
                incident_id
            )
        )


# ============================================================
# INCIDENT DETAIL
# ============================================================

class IncidentDetailScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
    ]

    def __init__(
        self,
        incident_id: str,
    ) -> None:

        super().__init__()

        self.incident_id = incident_id

    def get_incident(
        self,
    ) -> dict[str, Any] | None:

        for incident in self.app.database.data[
            "incidents"
        ]:

            if (
                incident["id"]
                == self.incident_id
            ):

                return incident

        return None

    def compose(self) -> ComposeResult:

        incident = self.get_incident()

        yield Header()

        if incident is None:

            yield Static(
                "Incident not found."
            )

            yield Footer()
            return

        with VerticalScroll():

            yield Static(
                incident["id"],
                classes="title",
            )

            location = incident["location"]

            yield Static(
                (
                    f"{incident['date']} "
                    f"{incident['time']}\n\n"
                    f"{location['general']}\n"
                    f"{location['specific']}"
                ),
                classes="description",
            )

            yield Static(
                "DIRECT OBSERVATIONS",
                classes="section-title",
            )

            yield Static(
                format_list(
                    incident[
                        "direct_observations"
                    ]
                )
            )

            yield Static(
                "UNKNOWN / NOT DETERMINED",
                classes="section-title",
            )

            yield Static(
                format_list(
                    incident["unknowns"]
                )
            )

            yield Static(
                "INTERPRETATIONS / HYPOTHESES",
                classes="section-title",
            )

            yield Static(
                format_list(
                    incident[
                        "interpretations_hypotheses"
                    ]
                )
            )

            yield Static(
                (
                    "OBSERVATION CONFIDENCE\n"
                    f"{incident['observation_confidence']}"
                ),
                classes="section-title",
            )

            if incident["witnesses"]:

                yield Static(
                    "WITNESSES",
                    classes="section-title",
                )

                yield Static(
                    format_list(
                        incident["witnesses"]
                    )
                )

        yield Footer()

    def action_back(self) -> None:
        self.app.pop_screen()


# ============================================================
# PEOPLE
# ============================================================

class PeopleScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
        Binding(
            "n",
            "new_person",
            "New Person",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with Vertical():

            yield Static(
                "PEOPLE",
                classes="title",
            )

            yield Button(
                "Create Person Record",
                id="new-person",
                variant="primary",
            )

            yield DataTable(
                id="people-table"
            )

        yield Footer()

    def on_mount(self) -> None:

        table = self.query_one(
            "#people-table",
            DataTable,
        )

        table.add_columns(
            "ID",
            "Age",
            "Height",
            "Clothing",
        )

        self.refresh_table()

    def refresh_table(self) -> None:

        table = self.query_one(
            "#people-table",
            DataTable,
        )

        table.clear()

        for person in self.app.database.data[
            "people"
        ]:

            description = person[
                "description"
            ]

            table.add_row(
                person["id"],
                description.get(
                    "approximate_age",
                    "",
                ),
                description.get(
                    "approximate_height",
                    "",
                ),
                description.get(
                    "clothing",
                    "",
                ),
            )

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_new_person(self) -> None:
        self.app.push_screen(
            PersonFormScreen()
        )

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id == "new-person":

            self.action_new_person()


class PersonFormScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with VerticalScroll():

            yield Static(
                "CREATE PERSON RECORD",
                classes="title",
            )

            fields = [

                ("Sex", "sex"),

                (
                    "Approximate Age",
                    "age",
                ),

                (
                    "Approximate Height",
                    "height",
                ),

                ("Hair", "hair"),

                (
                    "Face Description",
                    "face",
                ),

                ("Clothing", "clothing"),

                (
                    "Distinguishing Features",
                    "features",
                ),
            ]

            for label, widget_id in fields:

                yield Label(label)

                yield Input(
                    id=f"person-{widget_id}"
                )

            yield Label(
                "Additional Notes"
            )

            yield TextArea(
                id="person-notes"
            )

            yield Button(
                "SAVE PERSON",
                id="save-person",
                variant="success",
            )

            yield Static(
                "",
                id="person-status",
                classes="status",
            )

        yield Footer()

    def action_back(self) -> None:
        self.app.pop_screen()

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id != "save-person":
            return

        db = self.app.database

        person_id = db.generate_id(
            "person"
        )

        person = {

            "id": person_id,

            "description": {

                "sex": self.query_one(
                    "#person-sex",
                    Input,
                ).value,

                "approximate_age":
                    self.query_one(
                        "#person-age",
                        Input,
                    ).value,

                "approximate_height":
                    self.query_one(
                        "#person-height",
                        Input,
                    ).value,

                "hair":
                    self.query_one(
                        "#person-hair",
                        Input,
                    ).value,

                "face":
                    self.query_one(
                        "#person-face",
                        Input,
                    ).value,

                "clothing":
                    self.query_one(
                        "#person-clothing",
                        Input,
                    ).value,

                "other_distinguishing_features":
                    self.query_one(
                        "#person-features",
                        Input,
                    ).value,
            },

            "notes": split_lines(
                self.query_one(
                    "#person-notes",
                    TextArea,
                ).text
            ),

            "related_incidents": [],

            "confirmed_identity": False,

            "created":
                datetime.now().isoformat(),
        }

        db.data["people"].append(
            person
        )

        db.save()

        self.query_one(
            "#person-status",
            Static,
        ).update(
            f"Saved: {person_id}"
        )


# ============================================================
# VEHICLES
# ============================================================

class VehiclesScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
        Binding(
            "n",
            "new_vehicle",
            "New Vehicle",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with Vertical():

            yield Static(
                "VEHICLES",
                classes="title",
            )

            yield Button(
                "Create Vehicle Record",
                id="new-vehicle",
                variant="primary",
            )

            yield DataTable(
                id="vehicle-table"
            )

        yield Footer()

    def on_mount(self) -> None:

        table = self.query_one(
            "#vehicle-table",
            DataTable,
        )

        table.add_columns(
            "ID",
            "Color",
            "Make",
            "Model",
            "Plate",
        )

        self.refresh_table()

    def refresh_table(self) -> None:

        table = self.query_one(
            "#vehicle-table",
            DataTable,
        )

        table.clear()

        for vehicle in self.app.database.data[
            "vehicles"
        ]:

            description = vehicle[
                "description"
            ]

            table.add_row(
                vehicle["id"],
                description.get(
                    "color",
                    "",
                ),
                description.get(
                    "make",
                    "",
                ),
                description.get(
                    "model",
                    "",
                ),
                description.get(
                    "partial_license_plate",
                    "",
                ),
            )

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_new_vehicle(self) -> None:
        self.app.push_screen(
            VehicleFormScreen()
        )

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id == "new-vehicle":

            self.action_new_vehicle()


class VehicleFormScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with VerticalScroll():

            yield Static(
                "CREATE VEHICLE RECORD",
                classes="title",
            )

            fields = [

                ("Make", "make"),

                ("Model", "model"),

                ("Color", "color"),

                (
                    "Approximate Year",
                    "year",
                ),

                (
                    "Body Type",
                    "body",
                ),

                (
                    "License Plate State",
                    "plate-state",
                ),

                (
                    "Partial License Plate",
                    "partial-plate",
                ),

                (
                    "Damage / Modifications",
                    "damage",
                ),

                (
                    "Stickers / Decals",
                    "stickers",
                ),

                (
                    "Other Features",
                    "features",
                ),
            ]

            for label, widget_id in fields:

                yield Label(label)

                yield Input(
                    id=f"vehicle-{widget_id}"
                )

            yield Button(
                "SAVE VEHICLE",
                id="save-vehicle",
                variant="success",
            )

            yield Static(
                "",
                id="vehicle-status",
                classes="status",
            )

        yield Footer()

    def action_back(self) -> None:
        self.app.pop_screen()

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id != "save-vehicle":
            return

        db = self.app.database

        vehicle_id = db.generate_id(
            "vehicle"
        )

        vehicle = {

            "id": vehicle_id,

            "description": {

                "make":
                    self.query_one(
                        "#vehicle-make",
                        Input,
                    ).value,

                "model":
                    self.query_one(
                        "#vehicle-model",
                        Input,
                    ).value,

                "color":
                    self.query_one(
                        "#vehicle-color",
                        Input,
                    ).value,

                "approximate_year":
                    self.query_one(
                        "#vehicle-year",
                        Input,
                    ).value,

                "body_type":
                    self.query_one(
                        "#vehicle-body",
                        Input,
                    ).value,

                "license_plate_state":
                    self.query_one(
                        "#vehicle-plate-state",
                        Input,
                    ).value,

                "partial_license_plate":
                    self.query_one(
                        "#vehicle-partial-plate",
                        Input,
                    ).value,

                "damage_modifications":
                    self.query_one(
                        "#vehicle-damage",
                        Input,
                    ).value,

                "stickers_decals":
                    self.query_one(
                        "#vehicle-stickers",
                        Input,
                    ).value,

                "other_features":
                    self.query_one(
                        "#vehicle-features",
                        Input,
                    ).value,
            },

            "confirmed_identity": False,

            "possible_match_notes": [],

            "related_incidents": [],

            "created":
                datetime.now().isoformat(),
        }

        db.data["vehicles"].append(
            vehicle
        )

        db.save()

        self.query_one(
            "#vehicle-status",
            Static,
        ).update(
            f"Saved: {vehicle_id}"
        )


# ============================================================
# EVIDENCE
# ============================================================

class EvidenceScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with Vertical():

            yield Static(
                "EVIDENCE",
                classes="title",
            )

            yield Button(
                "Create Evidence Record",
                id="new-evidence",
                variant="primary",
            )

            yield DataTable(
                id="evidence-table"
            )

        yield Footer()

    def on_mount(self) -> None:

        table = self.query_one(
            "#evidence-table",
            DataTable,
        )

        table.add_columns(
            "ID",
            "Type",
            "File Path",
        )

        self.refresh_table()

    def refresh_table(self) -> None:

        table = self.query_one(
            "#evidence-table",
            DataTable,
        )

        table.clear()

        for evidence in self.app.database.data[
            "evidence"
        ]:

            table.add_row(
                evidence["id"],
                evidence["type"],
                evidence["file_path"],
            )

    def action_back(self) -> None:
        self.app.pop_screen()

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id == "new-evidence":

            self.app.push_screen(
                EvidenceFormScreen()
            )


class EvidenceFormScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with VerticalScroll():

            yield Static(
                "CREATE EVIDENCE RECORD",
                classes="title",
            )

            yield Label(
                "Evidence Type"
            )

            yield Select(
                [
                    ("Photo", "Photo"),
                    ("Video", "Video"),
                    ("Audio", "Audio"),
                    ("Document", "Document"),
                    (
                        "Screenshot",
                        "Screenshot",
                    ),
                    ("Other", "Other"),
                ],
                value="Photo",
                id="evidence-type",
            )

            yield Label(
                "File Path / Location"
            )

            yield Input(
                id="evidence-path"
            )

            yield Label(
                "Description"
            )

            yield TextArea(
                id="evidence-description"
            )

            yield Button(
                "SAVE EVIDENCE",
                id="save-evidence",
                variant="success",
            )

            yield Static(
                "",
                id="evidence-status",
                classes="status",
            )

        yield Footer()

    def action_back(self) -> None:
        self.app.pop_screen()

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id != "save-evidence":
            return

        db = self.app.database

        evidence_id = db.generate_id(
            "evidence"
        )

        evidence = {

            "id": evidence_id,

            "type":
                self.query_one(
                    "#evidence-type",
                    Select,
                ).value,

            "file_path":
                self.query_one(
                    "#evidence-path",
                    Input,
                ).value,

            "description": split_lines(
                self.query_one(
                    "#evidence-description",
                    TextArea,
                ).text
            ),

            "linked_incidents": [],

            "created":
                datetime.now().isoformat(),
        }

        db.data["evidence"].append(
            evidence
        )

        db.save()

        self.query_one(
            "#evidence-status",
            Static,
        ).update(
            f"Saved: {evidence_id}"
        )


# ============================================================
# SEARCH
# ============================================================

class SearchScreen(Screen):

    BINDINGS = [
        Binding(
            "escape",
            "back",
            "Back",
        ),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with VerticalScroll():

            yield Static(
                "SEARCH DATABASE",
                classes="title",
            )

            yield Input(
                placeholder=(
                    "Search incidents, people, "
                    "vehicles, evidence..."
                ),
                id="search-input",
            )

            yield Button(
                "SEARCH",
                id="search-button",
                variant="primary",
            )

            yield Static(
                "",
                id="search-results",
            )

        yield Footer()

    def action_back(self) -> None:
        self.app.pop_screen()

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id != "search-button":
            return

        term = self.query_one(
            "#search-input",
            Input,
        ).value.lower().strip()

        if not term:
            return

        results = []

        for category in (
            "incidents",
            "people",
            "vehicles",
            "evidence",
        ):

            for item in self.app.database.data[
                category
            ]:

                searchable_text = json.dumps(
                    item,
                    ensure_ascii=False,
                ).lower()

                if term in searchable_text:

                    results.append(
                        f"{category[:-1].upper()}: "
                        f"{item['id']}"
                    )

        output = (
            "\n".join(results)
            if results
            else "No matches found."
        )

        self.query_one(
            "#search-results",
            Static,
        ).update(output)


# ============================================================
# MAIN APPLICATION
# ============================================================

class FieldLogApp(App):

    TITLE = APP_NAME
    SUB_TITLE = (
        "Offline Observation Documentation"
    )

    CSS = """
    Screen {
        background: $surface;
    }

    .title {
        text-align: center;
        text-style: bold;
        margin: 1 0;
        padding: 1;
    }

    .description {
        padding: 1 2;
        margin-bottom: 1;
    }

    .section-title {
        text-style: bold;
        margin-top: 2;
        padding: 1;
        background: $primary-background;
    }

    .help-text {
        color: $text-muted;
        padding: 1;
    }

    .status {
        padding: 1;
        margin: 1;
    }

    .stats {
        height: auto;
        margin: 1;
    }

    .stat {
        width: 1fr;
        height: 6;
        margin: 1;
        padding: 1;
        text-align: center;
        border: solid $primary;
    }

    Button {
        width: 100%;
        margin: 1;
    }

    Input {
        margin: 0 1 1 1;
    }

    Label {
        margin: 1 1 0 1;
    }

    TextArea {
        height: 10;
        margin: 1;
    }

    DataTable {
        height: 1fr;
        margin: 1;
    }

    #dashboard {
        padding: 1;
    }

    #incident-form {
        padding: 1;
    }
    """

    BINDINGS = [
        Binding(
            "q",
            "quit",
            "Quit",
        ),
    ]

    def __init__(self) -> None:

        super().__init__()

        self.database = Database()

    def on_mount(self) -> None:

        self.push_screen(
            DashboardScreen()
        )

    def action_quit(self) -> None:

        self.database.save()

        self.exit()


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    app = FieldLogApp()

    app.run()
