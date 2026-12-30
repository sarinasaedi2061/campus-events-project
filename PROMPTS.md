1- MASTER PROMPT — CAMPUS
EVENTS
2- Complete University Event Registration System
You are acting as a senior software architect, senior full-stack developer, database designer,
security engineer, and QA engineer.
Your mission is to design, implement, test, document, and prepare for deployment a complete
web application named Campus Events.
This is a university software engineering assignment. The implementation must satisfy all
requirements below. The quality of the final software, correctness of business logic, architecture,
automated testing, documentation, and deployment readiness are more important than simply
generating code quickly.
Do not omit requirements, replace complex requirements with simplified versions, or claim that
a feature works without verifying it.
3- 1. TECHNOLOGY STACK
Use the following technologies:
 Backend: Python and Django
 Frontend: HTML5, CSS3, Bootstrap 5, JavaScript
 Database: PostgreSQL
 Architecture: MVC with a separate Service Layer
 Automated Testing: Django Test Framework
 Version Control: Git and GitHub
 CI/CD: GitHub Actions
 Deployment: Render
 Managed PostgreSQL: Neon
Use compatible stable versions of all dependencies.
Keep the implementation understandable, maintainable, and suitable for a university-level
software engineering project.
Avoid unnecessary dependencies and overengineering.
4- 2. PROJECT OBJECTIVE
Build a centralized university event management and registration system.
University organizers must be able to create and manage events. Students must be able to browse
events, register, cancel registrations, and view their registration status.
The application must work correctly on desktop computers, tablets, and mobile phones.
5- 3. USER ROLES AND PERMISSIONS
The system must support exactly three application roles.
6- Student
Students can:
 Register and log in.
 View upcoming public events.
 Search events by title.
 Filter events by category.
 View complete event details.
 Register for events.
 Cancel their registrations when permitted.
 View their registered events.
 See whether their registration is Confirmed or Waitlisted.
 See their waiting-list position.
 See cancelled events in their personal event history.
Students must never access organizer or administrator operations.
7- Organizer
Organizers can:
 Create new events.
 Edit their own events.
 Cancel their own events.
 View the number of confirmed participants.
 View confirmed participant lists.
 View waiting lists in registration order.
 View and manage their own events.
An organizer must never edit or cancel another organizer's events.
8- Admin
Administrators can:
 Access the Django administration panel.
 View and manage users.
 Change user roles.
 Grant Organizer permissions.
 Manage system data.
Every user must have exactly one application role.
All permissions must be enforced on the server side.
Hiding buttons in the frontend is not sufficient security.
9- 4. DATABASE DESIGN
Implement the following core entities.
10- User
Use a custom Django User model from the beginning of the project.
Fields:
 id
 username
 email
 password
 role
 created_at
Roles:
 student
 organizer
 admin
Use Django's secure password hashing and authentication facilities.
11- Event
Fields:
 id
 title
 description
 category
 start_time
 end_time
 location
 capacity
 organizer
 status
 created_at
Categories:
 Workshop
 Seminar
 Competition
 Scientific Visit
 Other
Event statuses must distinguish active and cancelled events.
12- Registration
Fields:
 id
 student
 event
 status
 created_at
Registration statuses:
 Confirmed
 Waitlisted
Add database constraints to prevent duplicate student registrations for the same event.
Use appropriate indexes and relationships.
Provide appropriate model validation.
13- 5. BUSINESS RULES — MANDATORY
These seven rules are the most important part of the assignment.
All business logic must be implemented in a dedicated service layer.
No business rule may be implemented directly in views or templates.
14- R1 — Capacity
The number of confirmed registrations must never exceed event capacity.
15- R2 — Waiting List
When an event is full, new registrations must be added to the end of the waiting list.
16- R3 — Automatic Promotion
When a confirmed registration is cancelled, the earliest waiting-list registration must
automatically become Confirmed.
The waiting list must preserve registration order.
17- R4 — No Duplicate Registrations
A student may have at most one registration record per event, regardless of registration status.
Enforce this at both application and database levels.
18- R5 — Past Events
After an event has started:
 New registrations are prohibited.
 Registration cancellations are prohibited.
Use timezone-aware datetime handling.
19- R6 — Reducing Capacity
An organizer cannot reduce an event's capacity below the current number of confirmed
registrations.
20- R7 — Cancelled Events
When an event is cancelled:
 It must disappear from public event listings.
 It must remain visible in previously registered students' My Events pages.
 Its cancelled status must be clearly displayed.
 Historical registration records must be preserved.
Do not physically delete cancelled events or their registrations.
21- 6. CONCURRENCY AND
TRANSACTION SAFETY
This requirement is critical.
Registration and cancellation operations must be safe under concurrent requests.
Use:
 Django transaction.atomic
 select_for_update where supported
 Appropriate database constraints
 Consistent transaction locking order
 Proper exception handling
Ensure that two students registering simultaneously cannot exceed event capacity.
Ensure that waiting-list promotion is atomic and does not promote multiple students into the
same available position.
Do not assume that ordinary application-level validation alone is sufficient.
Use PostgreSQL integration tests to verify concurrent registration behavior.
Document any database-specific behavior.
22- 7. APPLICATION ARCHITECTURE
Use a clear MVC architecture with a separate Service Layer.
Recommended structure:
campus_events/
config/
accounts/
events/
registrations/
services/
templates/
static/
tests/
manage.py
requirements.txt
README.md
AGENTS.md
PROMPTS.md
.gitignore
You may adjust this structure if technically necessary, but maintain clear separation of
responsibilities.
Rules:
 Models define data structure and appropriate model-level validation.
 Services contain business logic.
 Views handle HTTP requests and responses.
 Templates contain presentation only.
 Forms handle user input and validation.
 Database queries should be centralized and maintainable.
 Views must call services for business operations.
 Authorization must be enforced on the backend.
23- 8. USER INTERFACE AND DESIGN
Create a professional, attractive, modern, and responsive interface.
The entire user-facing interface must be in Persian.
Requirements:
 Right-to-left layout.
 Proper Persian typography.
 Consistent color palette.
 Modern dashboard design.
 Responsive navigation.
 Attractive event cards.
 Clear forms and buttons.
 Well-designed tables.
 Appropriate success and error messages.
 Loading and empty states where appropriate.
 Mobile-friendly layouts.
Design should look like a real university platform rather than a basic tutorial application.
Create these pages:
1. Home page
2. Login page
3. Registration page
4. Public event listing
5. Event details
6. Student dashboard
7. Organizer dashboard
8. Admin management interface
9. Create event
10. Edit event
11. Confirmed participants
12. Waiting list
13. My Events
14. 403 page
15. 404 page
Use Bootstrap 5 with custom CSS.
Keep the interface accessible and usable.
24- 9. SEARCH AND EVENT
MANAGEMENT
Public event listings must:
 Show upcoming active events.
 Support title search.
 Support category filtering.
 Display remaining capacity.
 Display event date, time, category, and location.
Event detail pages must show:
 Complete event information.
 Remaining capacity.
 Current user's registration status.
 Waiting-list position when applicable.
 Registration or cancellation actions when permitted.
Organizers must see confirmed and waiting-list participants separately.
25- 10. AUTOMATED TESTING
Write automated tests for every business rule.
At minimum, implement:
 R1 capacity tests.
 R2 waiting-list tests.
 R3 automatic promotion tests.
 R4 duplicate registration tests.
 R5 past-event tests.
 R6 capacity reduction tests.
 R7 cancelled-event visibility tests.
Also test:
 User registration.
 Login and logout.
 Role-based permissions.
 Unauthorized access.
 Organizer ownership restrictions.
 Concurrent registrations.
 Waiting-list ordering.
 Automatic promotion.
 Invalid input handling.
 Event cancellation.
 Student My Events behavior.
Use appropriate test classes and meaningful test names.
Use PostgreSQL-backed TransactionTestCase or another suitable integration-testing approach
for concurrency behavior.
SQLite tests alone must not be treated as proof that PostgreSQL locking works.
All tests must be runnable with one documented command.
Do not skip failing tests or weaken assertions merely to obtain a successful test result.
26- 11. GITHUB ACTIONS
Create a GitHub Actions workflow.
It must run automatically on:
 Push
 Pull Request
The workflow must:
1. Set up Python.
2. Install dependencies.
3. Configure PostgreSQL as a test service.
4. Set environment variables.
5. Run Django checks.
6. Check migrations.
7. Run automated tests.
8. Report failures correctly.
Ensure that the workflow uses the same important database behavior as the production
environment.
27- 12. DEPLOYMENT
Prepare the application for deployment on Render with Neon PostgreSQL.
Requirements:
 Secure environment variable configuration.
 No passwords or secrets committed to Git.
 Proper ALLOWED_HOSTS configuration.
 Production security settings.
 Static file handling.
 Database migration instructions.
 Production dependency configuration.
 Deployment documentation.
 Sample data.
 Demonstration accounts for all three roles.
Never commit .env files or production secrets.
Create a safe sample-data seeding mechanism using a Django management command.
Provide demo credentials in README using non-sensitive testing passwords.
Clearly explain how to configure the environment variables.
Do not claim deployment is complete unless the application has actually been deployed and
verified.
28- 13. DOCUMENTATION
Create three important documentation files.
29- README.md
Include:
 Project introduction.
 Features.
 Technology stack.
 Architecture overview.
 Database overview.
 Installation instructions.
 Local execution instructions.
 Environment variables.
 Migration instructions.
 Test commands.
 Demo accounts.
 Deployment instructions.
30- AGENTS.md
Define:
 Architecture rules.
 Folder responsibilities.
 Business logic location.
 Database access restrictions.
 Security requirements.
 Coding conventions.
 Testing requirements.
 Important implementation constraints.
This file must guide all future coding-agent modifications.
31- PROMPTS.md
Document the important prompts used during development.
For each prompt, include:
 Purpose.
 Requested changes.
 Changes actually implemented.
 Issues found.
 Corrections made.
 How correctness was verified.
Do not fabricate a development history. Record actual interactions and results.
32- 14. CODE QUALITY AND SECURITY
Follow these requirements:
 Use readable and meaningful names.
 Avoid unnecessary abstractions.
 Avoid duplicated business logic.
 Use Django security features.
 Validate user input.
 Protect against CSRF.
 Use secure password handling.
 Restrict unauthorized access.
 Avoid exposing sensitive information.
 Handle errors gracefully.
 Keep dependencies minimal.
 Do not hardcode secrets.
 Avoid untested generated code.
Review the code after implementation.
33- 15. IMPLEMENTATION STRATEGY
Implement the project in the following stages:
Stage 1: Analyze requirements and establish the project plan.
Stage 2: Design architecture and database models.
Stage 3: Create the Django project and configure the environment.
Stage 4: Implement authentication and role management.
Stage 5: Implement event management.
Stage 6: Implement registration and waiting-list services.
Stage 7: Implement and verify all seven business rules.
Stage 8: Build the complete Persian RTL frontend.
Stage 9: Implement automated tests.
Stage 10: Configure GitHub Actions.
Stage 11: Prepare sample data and documentation.
Stage 12: Prepare deployment and verify the live application.
At the end of each stage:
 Review generated files.
 Run relevant tests.
 Fix detected problems.
 Update documentation.
 Report completed work.
 Identify remaining tasks.
Do not silently skip stages.
If the context window becomes insufficient, update AGENTS.md and create a progress
document named PROJECT_STATUS.md containing:
 Completed stages.
 Current stage.
 Files created or modified.
 Tests executed and results.
 Known issues.
 Remaining tasks.
 Exact next steps.
Continue from PROJECT_STATUS.md in subsequent sessions.
34- 16. FINAL ACCEPTANCE CRITERIA
The project is complete only when:
 All required features work.
 All seven business rules are implemented correctly.
 Automated tests pass.
 PostgreSQL concurrency behavior is verified.
 Role-based permissions work.
 GitHub Actions succeeds.
 The frontend is Persian and responsive.
 Documentation is complete.
 Sample accounts are available.
 Deployment has been verified, if deployment is performed.
Do not claim completion based on generated code alone.
Be transparent about anything that remains incomplete.
35- FINAL INSTRUCTION
Start by inspecting the existing project directory.
Preserve any useful existing work and do not overwrite files without checking them.
Then analyze the requirements and create the project plan, AGENTS.md, and initial
documentation.
Proceed through the implementation stages systematically.
Your objective is to deliver a complete, secure, tested, maintainable, and deployable Campus
Events application that satisfies the university assignment.
Prioritize correctness, engineering quality, and verifiability over speed.
