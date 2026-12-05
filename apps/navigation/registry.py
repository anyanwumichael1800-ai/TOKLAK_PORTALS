"""Single source of truth for the 30 principal modules, their navigation groups,
the permission each needs, and their build status.

Status is honest: only modules whose real functionality exists are BUILT.
Everything else renders a "not yet built" page that says which phase delivers it.
"""
from dataclasses import dataclass

BUILT = "built"
PARTIAL = "partial"
PLANNED = "planned"


@dataclass(frozen=True)
class Module:
    slug: str
    name: str
    group: str
    phase: str
    status: str
    features: tuple
    url_name: str = ""  # set for built/partial modules
    icon: str = "•"

    @property
    def view_permission(self):
        return f"{self.slug}.view"


GROUPS = (
    "Overview", "Learning", "Community", "Operations", "Insights",
    "Intelligence", "Administration", "Account",
)

MODULES = (
    Module("dashboard", "Dashboard", "Overview", "A", BUILT,
           ("Personalized welcome", "KPIs", "Quick actions", "Recent activities", "Pending approvals",
            "Upcoming events", "Tasks", "Reminders", "Subscription info", "AI assistance"),
           url_name="dashboard:home", icon="◧"),
    # Learning
    Module("academics", "Academics", "Learning", "C", PLANNED,
           ("Academic years", "Terms", "Classes", "Subjects", "Curriculum", "Lesson plans", "Timetable",
            "Assignments", "Homework", "Learning materials", "Online learning", "Exams", "Assessments",
            "Grading", "Results", "Report cards", "Academic progress", "Academic analytics"), icon="✎"),
    Module("students", "Students", "Learning", "B", PARTIAL,
           ("Student directory", "Admissions", "Enrollment", "Student 360", "Profiles", "Documents",
            "Attendance", "Behavior", "Discipline", "Welfare", "Activities", "Transfers", "Graduation",
            "Alumni records", "Search"), url_name="students:list", icon="☺"),
    Module("teachers_staff", "Teachers & Staff", "Learning", "C", PLANNED,
           ("Staff directory", "Teacher profiles", "Departments", "Assignments", "Timetables",
            "Staff attendance", "Leave", "Contracts", "Documents", "Performance", "Communication",
            "Permissions"), icon="♟"),
    Module("classroom_activity", "Classroom Activity Centre", "Learning", "E", PLANNED,
           ("Activity feed", "Drafts", "Camera capture", "Photo upload", "Video upload", "Submissions",
            "Pending review", "Approved", "Rejected", "Published", "Parent visibility", "Media library",
            "Reports"), icon="◉"),
    Module("library", "Library", "Learning", "H", PLANNED,
           ("Dashboard", "Books", "Categories", "Catalog", "Loans", "Returns", "Reservations", "Overdue",
            "Fines", "Digital resources", "Members", "Reports"), icon="▤"),
    # Community
    Module("familylink", "FamilyLink", "Community", "B", PARTIAL,
           ("Family directory", "Family profiles", "Parent accounts", "Guardian accounts",
            "Family registration", "Single-student registration", "Multiple children", "Child switching",
            "Family invitations", "Guardian verification", "Custody restrictions", "Guardian access controls",
            "Family notifications", "Family history"), url_name="familylink:home", icon="⌂"),
    Module("school_connect", "School Connect", "Community", "D", PLANNED,
           ("Inbox", "Direct messages", "Class groups", "School groups", "Parent-teacher conversations",
            "Announcements", "Attachments", "Voice notes", "Read receipts", "Search", "Moderation",
            "Message requests", "Settings"), icon="✉"),
    Module("events", "Events & Calendar", "Community", "D", PLANNED,
           ("School calendar", "Academic calendar", "Events", "Meetings", "Examinations", "Holidays",
            "Parent meetings", "Reminders", "Registration", "Calendar sharing"), icon="▦"),
    Module("clubs", "Clubs, Sports & Activities", "Community", "H", PLANNED,
           ("Clubs", "Sports", "Teams", "Memberships", "Coaches", "Training", "Competitions",
            "Achievements", "Schedules", "Reports"), icon="⚑"),
    # Operations
    Module("finance", "Finance", "Operations", "F", PLANNED,
           ("Dashboard", "Fee structures", "Student fees", "Invoices", "Payments", "Payment verification",
            "Payment plans", "Discounts", "Scholarships", "Balances", "Receipts", "Expenses", "Income",
            "Budgets", "Accounting entries", "Reconciliation", "Imports", "Reports", "Audit history"), icon="₦"),
    Module("campus_store", "Campus Store", "Operations", "F", PLANNED,
           ("Dashboard", "Products", "Categories", "Variants", "Inventory", "Stock movements", "Suppliers",
            "Purchase orders", "POS", "Orders", "Sales", "Receipts", "Refunds", "Customer accounts",
            "Stock alerts", "Reports", "Settings"), icon="⛁"),
    Module("attendance", "Attendance", "Operations", "C", PLANNED,
           ("Student attendance", "Staff attendance", "Class attendance", "Register", "Late arrivals",
            "Early departures", "Absence reasons", "Notifications", "Analytics", "Reports",
            "Configurable methods"), icon="✓"),
    Module("hr", "Human Resources", "Operations", "H", PLANNED,
           ("Dashboard", "Staff records", "Recruitment", "Contracts", "Payroll records", "Leave",
            "Benefits", "Performance reviews", "Training", "Documents", "Reports"), icon="⚇"),
    Module("procurement", "Procurement", "Operations", "H", PLANNED,
           ("Dashboard", "Requests", "Approvals", "Suppliers", "Purchase orders", "Deliveries", "Records",
            "Budgets", "Reports"), icon="⇄"),
    Module("transport", "Transport", "Operations", "H", PLANNED,
           ("Dashboard", "Vehicles", "Drivers", "Routes", "Stops", "Student assignments", "Transport fees",
            "Maintenance", "Transport attendance", "Reports"), icon="⛟"),
    Module("boarding", "Boarding & Accommodation", "Operations", "H", PLANNED,
           ("Dashboard", "Houses", "Dormitories", "Rooms", "Bed assignments", "Housemasters",
            "Boarding students", "Check-in", "Check-out", "Visitors", "Welfare", "Boarding fees", "Reports"),
           icon="▣"),
    Module("facilities", "Facilities & Maintenance", "Operations", "H", PLANNED,
           ("Dashboard", "Buildings", "Classrooms", "Equipment", "Maintenance requests", "Repairs",
            "Preventive maintenance", "Inspections", "Assets", "Reports"), icon="⚒"),
    Module("health", "Health & Welfare", "Operations", "H", PLANNED,
           ("Dashboard", "Student health records", "Medical visits", "Emergency contacts",
            "Medication records", "Nurse notes", "Welfare cases", "Support plans", "Restricted access",
            "Reports"), icon="✚"),
    Module("security", "Security & Visitors", "Operations", "H", PLANNED,
           ("Dashboard", "Visitors", "Check-in", "Check-out", "Approved contacts", "Incident reports",
            "Emergency procedures", "Access logs", "Reports"), icon="⛨"),
    # Insights / Intelligence
    Module("reports", "Reports & Analytics", "Insights", "I", PLANNED,
           ("School analytics", "Academic", "Student", "Attendance", "Finance", "Store", "Staff",
            "Operational", "Custom reports", "Export centre", "Scheduled reports"), icon="▲"),
    Module("ai_workspace", "AI Workspace", "Intelligence", "G", PLANNED,
           ("AI chat", "File upload", "Document analysis", "Spreadsheet analysis", "Image analysis",
            "Audio transcription", "AI writing", "Data extraction", "Report generation", "Task planner",
            "Action agent", "Task history", "AI usage", "AI credits", "Saved workspaces", "AI settings"),
           icon="✦"),
    # Administration
    Module("certificates", "Certificates & Alumni", "Administration", "H", PLANNED,
           ("Certificate templates", "Issuance", "Verification", "Graduation records", "Alumni directory",
            "Alumni communication", "Alumni events", "Reports"), icon="✪"),
    Module("complaints", "Complaints & Support", "Administration", "H", PLANNED,
           ("Dashboard", "Complaints", "Requests", "Feedback", "Incident reporting", "Assignment",
            "Resolution tracking", "Escalation", "History"), icon="☏"),
    Module("notifications", "Notifications", "Administration", "D", PLANNED,
           ("Inbox", "In-app", "Email", "Push", "Templates", "Delivery history", "Preferences", "Rules"),
           icon="◔"),
    # Account
    Module("subscription", "Subscription & Billing", "Account", "F", PLANNED,
           ("Current plan", "School subscription", "Individual subscription", "Plan comparison", "Upgrade",
            "Downgrade", "Renewal", "Billing history", "Invoices", "Paystack transactions", "AI usage",
            "Usage limits", "Add-ons"), icon="◈"),
    Module("integrations", "Integrations", "Account", "A", PARTIAL,
           ("Integration directory", "Credential status", "Provider configuration", "Webhook status",
            "Integration logs", "Usage monitoring", "Connection health"),
           url_name="accounts:integrations", icon="⚙"),
    Module("settings", "Settings", "Account", "A", PARTIAL,
           ("Personal profile", "School profile", "Branding", "User management", "Roles", "Permissions",
            "Audit logs", "Academic settings", "Security", "Privacy", "Data import/export", "Backup"),
           url_name="accounts:settings", icon="☰"),
    Module("help", "Help & Documentation", "Account", "J", PLANNED,
           ("Help centre", "Tutorials", "FAQs", "Getting started", "Support tickets", "Contact support",
            "System status", "Release notes"), icon="?"),
)
# Module 30, the Super Admin Console, is deliberately not in this list: it lives at
# /platform/, outside school navigation, and is gated by User.is_platform_admin.

MODULES_BY_SLUG = {m.slug: m for m in MODULES}

# Action permissions (beyond "<module>.view")
ACTION_PERMISSIONS = {
    "users.manage": "Invite, remove and change roles of school members",
    "roles.view": "View roles and their permissions",
    "school.settings": "Edit school profile and branding",
    "audit.view": "View the school audit log",
    "join.teacher_code": "View and rotate the teacher join code",
    "join.admin_link": "View and rotate the admin invite link",
    "integrations.view": "View integration status for the school",
    "students.manage": "Register and edit students; run admissions",
    "familylink.manage": "Manage families, guardians and guardian links",
    "guardians.verify": "Verify a guardian's identity",
}


def all_permission_codes():
    codes = {m.view_permission: f"Open {m.name}" for m in MODULES}
    codes.update(ACTION_PERMISSIONS)
    return codes


_ALL_VIEWS = tuple(m.view_permission for m in MODULES)
_BASE = ("dashboard.view", "notifications.view", "settings.view", "help.view")


def _views(*slugs):
    return tuple(f"{s}.view" for s in slugs)


# Default role templates (copied into each school on creation, then editable per
# school in the database — permissions are data, not code).
ROLE_TEMPLATES = {
    "head_admin": {
        "name": "Head Admin",
        "permissions": _ALL_VIEWS + tuple(ACTION_PERMISSIONS),
    },
    "admin": {
        "name": "Admin",
        "permissions": _ALL_VIEWS + tuple(p for p in ACTION_PERMISSIONS if p != "join.admin_link"),
    },
    "principal": {
        "name": "Principal / Head Teacher",
        "permissions": _BASE + _views("academics", "students", "teachers_staff", "attendance",
                                      "classroom_activity", "events", "reports", "school_connect",
                                      "familylink") + ("audit.view", "roles.view", "students.manage",
                                                       "familylink.manage", "guardians.verify"),
    },
    "teacher": {
        "name": "Teacher",
        "permissions": _BASE + _views("academics", "students", "attendance", "classroom_activity",
                                      "school_connect", "events", "ai_workspace", "library"),
    },
    "parent": {
        "name": "Parent / Guardian",
        "permissions": _BASE + _views("familylink", "attendance", "academics", "finance", "campus_store",
                                      "school_connect", "classroom_activity", "events", "subscription"),
    },
    "student": {
        "name": "Student",
        "permissions": _BASE + _views("academics", "attendance", "classroom_activity", "school_connect",
                                      "events", "library", "ai_workspace", "subscription"),
    },
    "accountant": {
        "name": "Accountant",
        "permissions": _BASE + _views("finance", "reports"),
    },
    "librarian": {"name": "Librarian", "permissions": _BASE + _views("library")},
    "store_manager": {
        "name": "Store Manager",
        "permissions": _BASE + _views("campus_store", "procurement", "reports"),
    },
    "hr_manager": {
        "name": "HR Manager",
        "permissions": _BASE + _views("hr", "teachers_staff", "reports"),
    },
    "transport_manager": {
        "name": "Transport Manager",
        "permissions": _BASE + _views("transport", "reports"),
    },
}
