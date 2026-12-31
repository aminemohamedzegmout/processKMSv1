"""Modal sign-in before any actor-specific page is built."""
from tkinter import messagebox, simpledialog, ttk

from data import identity
from database import get_connection, get_all_employees


class AccountPicker(simpledialog.Dialog):
    def __init__(self, app, title, accounts):
        self.accounts = accounts
        super().__init__(app, title)

    def body(self, master):
        self.choice = ttk.Combobox(master, state='readonly', width=40,
                                   values=[f'{r[0]} · {r[1]}' for r in self.accounts])
        self.choice.pack(padx=15, pady=15)
        self.choice.current(0)
        return self.choice

    def apply(self):
        self.result = self.accounts[self.choice.current()][0]


def challenge(app, target):
    name = next((row[1] for row in get_all_employees() if row[0] == target), None)
    if name is None:
        return False
    title = app.tr('auth.signin')
    password = simpledialog.askstring(title, app.tr('auth.enter', name=name), show='*', parent=app)
    if password is None:
        return False
    if identity.authenticate(get_connection(), target, password):
        return True
    messagebox.showwarning(title, app.tr('auth.denied'), parent=app)
    return False


def _new_password(app, name):
    title = app.tr('auth.password')
    while True:
        value = simpledialog.askstring(title, app.tr('auth.new', name=name, length=identity.MIN_LENGTH),
                                       show='*', parent=app)
        if value is None:
            return None
        if len(value.strip()) < identity.MIN_LENGTH:
            messagebox.showwarning(title, app.tr('auth.length', length=identity.MIN_LENGTH), parent=app)
            continue
        again = simpledialog.askstring(title, app.tr('auth.confirm'), show='*', parent=app)
        if again is None:
            return None
        if value == again:
            return value
        messagebox.showwarning(title, app.tr('auth.mismatch'), parent=app)


def sign_in(app):
    db = get_connection()
    if not identity.enrolled(db):
        admin = identity.admin_for_setup(db)
        if not admin:
            messagebox.showerror(app.tr('auth.signin'), app.tr('auth.no_admin'), parent=app)
            return None
        value = _new_password(app, admin[1])
        if value is None:
            return None
        identity.set_password(db, admin[0], value)
        return admin[0]
    choices = db.execute('SELECT id,name FROM actors JOIN actor_credentials ON actors.id=actor_id '
                         'ORDER BY name').fetchall()
    while choices:
        target = AccountPicker(app, app.tr('auth.signin'), choices).result
        if target is None or challenge(app, target):
            return target
    return None


def manage_password(app):
    actor = app.current_user_actor_id
    rows = get_all_employees()
    target = actor
    if app._current_user_role() == 'Admin':
        target = AccountPicker(app, app.tr('auth.password'), rows).result
    if target is None or not challenge(app, actor):
        return
    name = next(row[1] for row in rows if row[0] == target)
    value = _new_password(app, name)
    if value is not None:
        identity.set_password(get_connection(), target, value, requester=actor)
        messagebox.showinfo(app.tr('auth.password'), app.tr('auth.saved', name=name), parent=app)
