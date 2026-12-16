"""Generates vtav-prod-architecture.excalidraw in the style of the original VTAV architecture board.

Layout: one row per src/ folder. Each row: folder tree on the left, then boxes from
"minimum" to "maximum growth", joined by blue arrows (same as the original board).
"""
import json
import pathlib
import random

OUT = pathlib.Path(__file__).resolve().parent.parent / "vtav-prod-architecture.excalidraw"

INK = "#1e1e1e"
BLUE = "#1971c2"
GREEN = "#2f9e44"   # new for BFF (prod)
ORANGE = "#f08c00"  # auth special case
RED = "#e03131"     # removed in prod
GREY = "#868e96"

FS = 16          # body font size
CH = 8.7         # approx. Excalifont char width at 16px
LH = FS * 1.25   # line height
PAD = 22
GAP_BLOCK = 14
TREE_STEP = 22   # vertical step between tree items
TREE_INDENT = 34

elements = []
rnd = random.Random(20261216)


def uid():
    return "".join(rnd.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-") for _ in range(21))


def base(kind, x, y, w, h, stroke=INK, **extra):
    e = {
        "id": uid(), "type": kind, "x": x, "y": y, "width": w, "height": h, "angle": 0,
        "strokeColor": stroke, "backgroundColor": "transparent", "fillStyle": "solid",
        "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1, "opacity": 100,
        "groupIds": [], "frameId": None, "roundness": None, "seed": rnd.randint(1, 2**31 - 1),
        "version": 1, "versionNonce": rnd.randint(1, 2**31 - 1), "isDeleted": False,
        "boundElements": [], "updated": 1796200000000, "link": None, "locked": False,
    }
    e.update(extra)
    elements.append(e)
    return e


def text(x, y, s, size=FS, color=INK):
    lines = s.split("\n")
    w = max(len(l) for l in lines) * CH * size / FS
    h = len(lines) * size * 1.25
    base("text", x, y, w, h, stroke=color, text=s, fontSize=size, fontFamily=5, textAlign="left",
         verticalAlign="top", containerId=None, originalText=s, autoResize=True, lineHeight=1.25)
    return w, h


def rect(x, y, w, h, color=INK, dashed=False):
    base("rectangle", x, y, w, h, stroke=color, roundness={"type": 3},
         strokeStyle="dashed" if dashed else "solid")


def line(x, y, pts, color=INK, width=2):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    base("line", x, y, max(xs) - min(xs), max(ys) - min(ys), stroke=color, strokeWidth=width,
         roundness={"type": 2}, points=pts, startBinding=None, endBinding=None,
         startArrowhead=None, endArrowhead=None, polygon=False)


def arrow(x, y, length):
    base("arrow", x, y, length, 0, stroke=BLUE, opacity=50, roundness={"type": 2},
         points=[[0, 0], [length, 0]], startBinding=None, endBinding=None,
         startArrowhead=None, endArrowhead="arrow", elbowed=False)


# ------------------------------------------------------------------ measuring
def measure(blocks):
    w = 0
    h = 0
    for i, (kind, val) in enumerate(blocks):
        if i:
            h += GAP_BLOCK
        if kind == "text":
            lines = val.split("\n")
            w = max(w, max(len(l) for l in lines) * CH)
            h += len(lines) * LH
        else:  # tree: list of (indent, label)
            w = max(w, max(ind * TREE_INDENT + len(lbl) * CH for ind, lbl in val) + 10)
            h += len(val) * TREE_STEP
    return w + 2 * PAD, h + 2 * PAD


def draw_tree(x, y, items, color=INK, size=FS):
    """Draws a folder tree with └ connectors, like the original board."""
    step = TREE_STEP * size / FS
    pos = []
    for i, (ind, lbl) in enumerate(items):
        tx = x + ind * TREE_INDENT
        ty = y + i * step
        text(tx, ty, lbl, size=size, color=color)
        pos.append((ind, tx, ty))
        if ind > 0:
            # find parent (closest previous item with smaller indent)
            for j in range(i - 1, -1, -1):
                if pos[j][0] == ind - 1:
                    px, py = pos[j][1] + 8, pos[j][2] + step * 0.9
                    break
            line(px, py, [[0, 0], [0, ty + step * 0.55 - py], [tx - px - 4, ty + step * 0.55 - py]], color=color)
    return len(items) * step


def draw_box(x, y, blocks, color=INK, dashed=False):
    w, h = measure(blocks)
    rect(x, y, w, h, color=color, dashed=dashed)
    cy = y + PAD
    for i, (kind, val) in enumerate(blocks):
        if i:
            cy += GAP_BLOCK
        if kind == "text":
            _, th = text(x + PAD, cy, val)
            cy += th
        else:
            cy += draw_tree(x + PAD, cy, val)
    return w, h


# ------------------------------------------------------------------ content
TREE_X = 0
BOX_X0 = 470
ARROW = 86
BOX_GAP = 16


def row(y, tree_items, box_lines, title_note=None, note_color=INK):
    """box_lines: list of rows of boxes; a box is (blocks, color, dashed, arrow_before)."""
    draw_tree(TREE_X + 60, y, tree_items, size=20)
    tree_h = len(tree_items) * TREE_STEP * 20 / FS
    if title_note:
        text(BOX_X0, y - 34, title_note, size=18, color=note_color)
    by = y
    total_h = 0
    for boxes in box_lines:
        x = BOX_X0
        line_h = 0
        for blocks, color, dashed, arrow_before in boxes:
            if arrow_before:
                arrow(x + 18, by + 60, ARROW - 36)
                x += ARROW
            elif x != BOX_X0:
                x += BOX_GAP
            w, h = draw_box(x, by, blocks, color, dashed)
            x += w
            line_h = max(line_h, h)
        by += line_h + 40
        total_h += line_h + 40
    return y, max(tree_h, total_h)


# Title
text(0, -260, "VTAV PROD", size=36)
text(0, -210, "Architecture · frontend + BFF → NORA → PostgreSQL", size=20)
text(0, -178, "Only for approved projects that require BFF + backend + DB. No DEMO mode.", size=16, color=GREY)

# Legend
lx = 1100
text(lx, -258, "Legend", size=18)
legend = [
    (INK, False, "Same as the current VTAV model"),
    (GREEN, False, "New in prod: BFF / server responsibilities"),
    (ORANGE, False, "auth: special module (session, routes, roles)"),
    (RED, True, "Removed in prod (moves to vtav-boilerplate-demo)"),
]
for i, (c, d, label) in enumerate(legend):
    rect(lx, -224 + i * 34, 40, 22, color=c, dashed=d)
    text(lx + 56, -224 + i * 34, label)
text(lx, -80, "[browser] runs in the user's browser · [server] runs only in VTAV's Node process", color=GREY)

rows_y = []
Y = 60

# ---------------- /components (unchanged)
y0, h = row(Y, [(0, "/components"), (1, "Button.vue"), (1, "Navbar.vue"), (1, "Modal.vue")], [[
    ([("text",
       "1. Cohesive responsibility\n    - Solves a clear and easy to identify visual or interactive responsibility\n"
       "2. Domain independence\n    - No specific business rules implied\n"
       "3. Configurable\n    - Personalization based on props, events, slots and styles\n"
       "4. Autonomy\n    - Manages its own visual responsibility without external modules\n"
       "5. Functional dependencies free\n    - Doesn't import services nor /modules composables\n"
       "6. Composable\n    - Plays well in combination with other components\n"
       "[browser + server render] Never imports anything from /modules or /server")],
     INK, False, False),
    ([("text", "How much can grow?\nAs much as the use cases may need, on modular\nstructured responsibilities"),
      ("tree", [(0, "/components"), (1, "/Modal"), (2, "Modal.vue"), (2, "ModalHeader.vue"), (2, "ModalBody.vue"), (2, "ModalFooter.vue")])],
     INK, False, True),
]])
rows_y.append(y0)
Y += h + 160

# ---------------- /modules (domain modules)
y0, h = row(Y, [(0, "/modules"), (1, "/tasks"), (2, "/components"), (3, "TaskList.vue")], [
    [
        ([("text",
           "/tasks Represents one functional responsibility (domain)\n\n"
           "/components Self contained components for this functionality\n\n"
           "No empty folders needed.\n\n"
           "No index.ts while there's no public API to expose.\n\n"
           "Modules don't need to implement their whole logic since day one.")],
         INK, False, False),
        ([("text", "How much can grow?\nA module can grow as much as the cohesion allows\nover its own functional responsibility"),
          ("tree", [(0, "/modules"), (1, "/tasks"), (2, "/components"), (2, "/composables"), (2, "/services"), (2, "/types"), (2, "index.ts")])],
         INK, False, True),
        ([("text",
           "[browser]\n"
           "/components Visual components and UI\n\n"
           "/composables Reactive state and functionality coordination\n\n"
           "/services Browser → BFF calls only: <dom>.api.ts → /api/<dom>\n\n"
           "[browser + server]\n"
           "/types Internal contract. Never NORA shapes or tokens\n\n"
           "index.ts Public API and module export(s)")],
         INK, False, False),
        ([("text", "Can modules grow more?\nYes, based on the required complexity a module\nmight require to scale up to the following"),
          ("tree", [(0, "/modules"), (1, "/tasks"), (2, "/constants"), (2, "/utils"), (2, "/schemas"), (2, "/adapters"), (2, "/guards")])],
         INK, False, True),
        ([("text",
           "[browser]\n"
           "/constants Shared constant values for the module\n\n"
           "/utils Module specific supporting functions\n\n"
           "/schemas UX validation schemas (NORA validates for real)\n\n"
           "/adapters Browser-side model transformation\n\n"
           "/guards UI rules by role: show or hide actions (UX only)")],
         INK, False, False),
        ([("text", "Does it talk to NORA?\nIt gets a server side when the first\nNORA data appears (scenarios 2 and 3)"),
          ("tree", [(0, "/modules"), (1, "/tasks"), (2, "/server"), (3, "tasks.nora.ts"), (3, "tasks.adapter.ts")])],
         GREEN, False, True),
        ([("text",
           "[server]\n"
           "/server Server-only code of the module\n\n"
           "<dom>.nora.ts Calls NORA through src/server/nora.ts\n"
           "and returns /types shapes\n\n"
           "<dom>.adapter.ts NORA ↔ /types translation,\n"
           "only when the mapping outgrows <dom>.nora.ts\n\n"
           "Rule: nothing in /server is imported from\n"
           "/components, /composables or /services")],
         GREEN, False, False),
    ],
    [
        ([("text",
           "Folders by scenario\n\n"
           "1 · Reactive, no persistence (state resets on reload)\n"
           "    /components + /composables + /types (+ /constants)\n\n"
           "2 · Read only (BFF → NORA → DB)\n"
           "    + /server  (+ /services when an island reloads or filters)\n\n"
           "3 · CRUD (BFF → NORA → DB)\n"
           "    + /services + /schemas + /guards\n\n"
           "Top of a module: its business logic becomes a NORA service.\n"
           "VTAV keeps presenting; NORA decides.")],
         GREEN, False, False),
    ],
])
rows_y.append(y0)
Y += h + 160

# ---------------- /modules/auth (special)
y0, h = row(Y, [(0, "/modules"), (1, "/auth"), (2, "/components"), (3, "LoginForm.vue"), (2, "/server"), (3, "session.ts")], [
    [
        ([("text",
           "/auth is a special module\n\n"
           "- The only module that creates and destroys the session\n"
           "  (HttpOnly cookie nora_session, lifetime = NORA JWT)\n\n"
           "- Other modules consume the session, never manage it\n\n"
           "- Feeds src/middleware.ts with route protection by role\n\n"
           "- NORA is the authority: users, roles and permissions\n"
           "  live in each project's database\n\n"
           "- No DEMO strategy: no localStorage, no PUBLIC_APP_ENV")],
         ORANGE, False, False),
        ([("text", "Its full shape"),
          ("tree", [(0, "/modules"), (1, "/auth"), (2, "/components"), (3, "LoginForm.vue"), (3, "UserMenu.vue"),
                    (2, "/composables"), (3, "useSession.ts"), (2, "/services"), (3, "auth.api.ts"),
                    (2, "/types"), (3, "auth.types.ts"), (2, "/server"), (3, "auth.nora.ts"), (3, "session.ts"), (3, "route-access.ts")])],
         ORANGE, False, True),
        ([("text",
           "[browser]\n"
           "auth.api.ts login() · logout() · getSession() → /api/auth/*\n\n"
           "useSession.ts Session + user (displayName, role) for the UI\n\n"
           "auth.types.ts Credentials, Session, User, Role\n\n"
           "[server]\n"
           "auth.nora.ts POST /auth/login to NORA\n\n"
           "session.ts Set, read and clear the cookie.\n"
           "Reads the user and role claims from the token\n\n"
           "route-access.ts Which routes need a session and which roles")],
         ORANGE, False, False),
        ([("text", "How auth crosses the folders"),
          ("tree", [(0, "/pages"), (1, "login.astro"), (1, "/api/auth"), (2, "login.ts → auth.nora.ts → NORA"),
                    (2, "session.ts → session.ts"), (2, "logout.ts → session.ts"),
                    (0, "src/middleware.ts → route-access.ts"), (0, "src/server/nora.ts → session.ts (Bearer)")])],
         ORANGE, False, True),
        ([("text",
           "Two layers of protection\n\n"
           "1. VTAV: middleware rejects early (no session → /login,\n"
           "   role not allowed → 403). It is UX and early rejection.\n\n"
           "2. NORA: every data request is checked again\n"
           "   (authenticate + authorize). This is the real security.\n\n"
           "Session expired → NORA 401 → cookie cleared → /login\n\n"
           "Open decision: the BFF decodes the role from the JWT\n"
           "(NORA verifies the signature on every call)\n"
           "or asks NORA GET /auth/me")],
         ORANGE, False, False),
    ],
])
rows_y.append(y0)
Y += h + 160

# ---------------- /server (new)
y0, h = row(Y, [(0, "/server"), (1, "nora.ts")], [[
    ([("text",
       "[server] /server Server-only code shared by all modules\n\n"
       "nora.ts The single HTTP client from VTAV to NORA:\n"
       "- session cookie → Authorization: Bearer\n"
       "- X-Project-Key: NORA picks the project's database\n"
       "- X-Forwarded-For: real user IP (from cf-connecting-ip)\n"
       "- NORA errors → NoraResult { ok, status, message }\n\n"
       "Never imported from browser code.\n"
       "Created with the auth BFF: its first real responsibility.")],
     GREEN, False, False),
    ([("text", "How much can grow?\nOnly with server responsibilities\nshared by several modules"),
      ("tree", [(0, "/server"), (1, "nora.ts"), (1, "respond.ts"), (1, "cache.ts")])],
     GREEN, False, True),
    ([("text",
       "respond.ts NoraResult → Response for API routes\n\n"
       "cache.ts Short TTL cache for frequent reads\n"
       "(only when a module reaches its top)\n\n"
       "Module-specific server code never lives here:\n"
       "it goes to /modules/<dom>/server")],
     GREEN, False, False),
]])
rows_y.append(y0)
Y += h + 160

# ---------------- middleware.ts (new)
y0, h = row(Y, [(0, "middleware.ts")], [[
    ([("text",
       "[server] Runs before every on-demand request\n\n"
       "1. Writes to /api/* only accept application/json (415 otherwise)\n\n"
       "2. Protected routes: no session → redirect to /login,\n"
       "   role not allowed → 403 (rules from auth/server/route-access.ts)\n\n"
       "CSRF: Astro security.checkOrigin stays enabled (default).\n"
       "Never disable it.")],
     GREEN, False, False),
]])
rows_y.append(y0)
Y += h + 160

# ---------------- /pages
y0, h = row(Y, [(0, "/pages"), (1, "index.astro"), (1, "login.astro"), (1, "/api"), (2, "/auth")], [[
    ([("text",
       "/pages Folder is an Astro reserved directory. Everything you put inside\n"
       "the /pages directory acts like routing\n\n"
       "index.astro = /\n\nlogin.astro = /login\n\n"
       "Folders inside /pages act like sub-levels\n\n"
       "/pages/tasks/[id].astro = /tasks/42\n\n"
       "/pages/api/tasks/index.ts = /api/tasks (BFF endpoint)")],
     INK, False, False),
    ([("text",
       "- Each file represents a page or a route\n\n"
       "- Pages are mainly implemented with Astro\n\n"
       "- Can import general components from /src/components\n\n"
       "- Can consume functionalities from /src/modules\n\n"
       "- Can use layouts from the shared /src/layouts folder\n\n"
       "- It doesn't directly implement internal module logic\n\n"
       "- API routes are thin: call the module's /server and respond\n\n"
       "- Pages that read NORA data render on demand (prerender = false)")],
     INK, False, False),
    ([("text", "The /pages folder can grow?\nYes, organized through directories that\nrepresent the navigation structure"),
      ("tree", [(0, "/pages"), (1, "index.astro"), (1, "login.astro"), (1, "/tasks"), (2, "index.astro"), (2, "[id].astro"),
                (1, "/api"), (2, "/auth"), (3, "login.ts · session.ts · logout.ts"), (2, "/tasks"), (3, "index.ts · [id].ts")])],
     INK, False, True),
    ([("text",
       "This structure allows to implement:\n\n"
       "- Static routes\n- Dynamic routes through parameters\n- Functional areas from the app\n"
       "- Authentication pages\n- Dashboards and other private interfaces\n"
       "- BFF endpoints: one /api/<dom> folder per module (green)\n- Custom error pages")],
     INK, False, False),
]])
rows_y.append(y0)
Y += h + 160

# ---------------- /layouts (unchanged)
y0, h = row(Y, [(0, "/layouts"), (1, "Layout.astro")], [[
    ([("text",
       "Unlike /components, a layout establishes the general composition of a\n"
       "webpage, while a component represents a particular piece of the UI\n\n"
       "Main characteristics:\n\n"
       "- Defines shared HTML structure\n- Centralizes general metadata\n"
       "- Provides the space where content is rendered through <slot />\n"
       "- Avoids repeating common structures on each webpage\n"
       "- Can incorporate general components such as Navbar and Footer")],
     INK, False, False),
    ([("text", "How much can grow?\nSpecialized layouts according to the\nnavigation experience needed"),
      ("tree", [(0, "/layouts"), (1, "MainLayout.astro"), (1, "AuthLayout.astro"), (1, "DashboardLayout.astro"),
                (1, "/components"), (2, "Header.astro"), (2, "Footer.astro"), (2, "Sidebar.astro")])],
     INK, False, True),
    ([("text",
       "A layout can incorporate:\n\n- Multiple slots for different content regions\n- Shared navigation components\n"
       "- Sidebars and headers\n- Metadata and SEO configuration\n- Responsive structure\n- Composition variants\n"
       "- Vue components only when interactivity is really needed\n"
       "- The user from the session (name, role) passed as props")],
     INK, False, False),
]])
rows_y.append(y0)
Y += h + 160

# ---------------- /styles (unchanged)
y0, h = row(Y, [(0, "/styles"), (1, "global.css"), (1, "tokens.css"), (1, "fonts.css")], [[
    ([("text",
       "As Tailwind CSS is involved in VTAV, global.css acts like\n"
       "the main entry point for global styles\n\n"
       "- Imports Tailwind CSS\n- Maps semantic tokens through @theme\n"
       "- Establishes the document general styles\n- Centralizes compatible CSS rules\n"
       "- Avoids duplicated visual configuration between pages and components\n\n"
       "We don't need separate files for each style category since day one")],
     INK, False, False),
    ([("text", "How much can grow?\nWhen the project grows enough, styles are\norganized by their own responsibilities"),
      ("tree", [(0, "/styles"), (1, "global.css"), (1, "/tokens"), (2, "color.css"), (2, "typography.css"), (2, "spacing.css"),
                (1, "/themes"), (2, "light.css"), (2, "dark.css"), (1, "/utilities"), (2, "custom-utilities.css")])],
     INK, False, True),
]])
rows_y.append(y0)
Y += h + 160

# ---------------- removed in prod + requirements
y_rm = Y
w1, h1 = draw_box(BOX_X0, y_rm, [("text",
    "Removed in prod (strategy for vtav-boilerplate-demo comes later)\n\n"
    "- PUBLIC_APP_ENV and the factory that chose DEMO / PRODUCTION (auth.config.ts)\n"
    "- auth.local.ts: localStorage session and DEMO credentials\n"
    "- AuthDemo.vue and every DEMO-only path\n"
    "- .local.ts strategies in any module")], RED, True)
draw_box(BOX_X0 + w1 + 40, y_rm, [("text",
    "Prod requires from day one\n\n"
    "- Astro Node adapter (on-demand rendering for pages and /api)\n"
    "- Server-only env: NORA_API_URL, NORA_PROJECT_KEY (never PUBLIC_)\n"
    "- A running NORA with this project's database\n"
    "- Deploy as a Node service (Coolify), behind Cloudflare Tunnel")], GREEN, False)
text(TREE_X + 60, y_rm, "Prod scope", size=20)

# ---------------- /src trunk
text(TREE_X, 0, "/src", size=22)
line(TREE_X + 20, 32, [[0, 0], [0, rows_y[-1] - 32 + 14]])
for ry in rows_y:
    line(TREE_X + 20, ry + 14, [[0, 0], [34, 0]])

scene = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": elements,
    "appState": {"gridSize": 20, "gridStep": 5, "gridModeEnabled": False, "viewBackgroundColor": "#ffffff"},
    "files": {},
}
OUT.write_text(json.dumps(scene, ensure_ascii=False, indent=1), encoding="utf-8")
print(OUT, len(elements), "elements")
