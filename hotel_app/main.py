import sys, sqlite3, csv
from pathlib import Path
from datetime import date, timedelta, datetime
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QTableWidget, QTableWidgetItem, QTabWidget, QLineEdit,
    QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox, QDialog, QFormLayout,
    QMessageBox, QHeaderView, QTextEdit, QFrame, QFileDialog, QAbstractItemView
)

BASE = Path(__file__).resolve().parent.parent
DB_PATH = BASE / "data" / "hotel_demo.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS guests(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            phone TEXT, email TEXT, address TEXT
        );
        CREATE TABLE IF NOT EXISTS rooms(
            id INTEGER PRIMARY KEY AUTOINCREMENT, room_no TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL, capacity INTEGER NOT NULL,
            price REAL NOT NULL, facilities TEXT, active INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY AUTOINCREMENT, guest_id INTEGER NOT NULL,
            room_id INTEGER NOT NULL, check_in TEXT NOT NULL, check_out TEXT NOT NULL,
            guests INTEGER NOT NULL, total REAL NOT NULL, status TEXT NOT NULL DEFAULT 'Reserved',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(guest_id) REFERENCES guests(id),
            FOREIGN KEY(room_id) REFERENCES rooms(id)
        );
        CREATE TABLE IF NOT EXISTS payments(
            id INTEGER PRIMARY KEY AUTOINCREMENT, booking_id INTEGER NOT NULL,
            amount REAL NOT NULL, method TEXT NOT NULL, paid_on TEXT NOT NULL,
            FOREIGN KEY(booking_id) REFERENCES bookings(id)
        );
        """)
        count = con.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]
        if count == 0:
            rooms = [
                ("101","Standard",2,2500,"Wi-Fi, AC, TV"),
                ("102","Standard",2,2500,"Wi-Fi, AC, TV"),
                ("201","Deluxe",3,3800,"Wi-Fi, AC, TV, Mini fridge"),
                ("202","Deluxe",3,3800,"Wi-Fi, AC, TV, Mini fridge"),
                ("301","Executive",3,5200,"Wi-Fi, AC, TV, Work desk"),
                ("302","Executive",3,5200,"Wi-Fi, AC, TV, Work desk"),
                ("401","Suite",4,7800,"Wi-Fi, AC, TV, Living area, Bathtub"),
                ("402","Suite",4,7800,"Wi-Fi, AC, TV, Living area, Bathtub"),
            ]
            con.executemany("INSERT INTO rooms(room_no,category,capacity,price,facilities) VALUES(?,?,?,?,?)", rooms)
            guests = [
                ("Aarav Sen","9876543210","aarav@example.com","Kolkata"),
                ("Mira Das","9830012345","mira@example.com","Howrah"),
                ("Rohan Mehta","9123456780","rohan@example.com","Durgapur"),
                ("Ishita Roy","9000011122","ishita@example.com","Siliguri"),
                ("Kabir Ghosh","9812345670","kabir@example.com","Kolkata"),
            ]
            con.executemany("INSERT INTO guests(name,phone,email,address) VALUES(?,?,?,?)", guests)
            today = date.today()
            samples = [
                (1,1,(today-timedelta(days=1)).isoformat(),(today+timedelta(days=2)).isoformat(),2,7500,"Checked-in"),
                (2,3,(today+timedelta(days=1)).isoformat(),(today+timedelta(days=4)).isoformat(),2,11400,"Reserved"),
                (3,5,(today-timedelta(days=8)).isoformat(),(today-timedelta(days=5)).isoformat(),1,15600,"Checked-out"),
                (4,7,(today+timedelta(days=3)).isoformat(),(today+timedelta(days=5)).isoformat(),3,15600,"Reserved"),
                (5,2,(today-timedelta(days=2)).isoformat(),(today-timedelta(days=1)).isoformat(),2,2500,"Checked-out"),
            ]
            con.executemany("""INSERT INTO bookings(guest_id,room_id,check_in,check_out,guests,total,status)
                               VALUES(?,?,?,?,?,?,?)""", samples)
            con.execute("INSERT INTO payments(booking_id,amount,method,paid_on) VALUES(3,15600,'Card',?)", ((today-timedelta(days=5)).isoformat(),))
            con.execute("INSERT INTO payments(booking_id,amount,method,paid_on) VALUES(5,2500,'UPI',?)", ((today-timedelta(days=1)).isoformat(),))

def money(v):
    return f"₹{float(v):,.0f}"

def overlaps(room_id, start, end, exclude=None):
    sql = """SELECT COUNT(*) FROM bookings WHERE room_id=? AND status!='Checked-out'
             AND NOT(check_out<=? OR check_in>=?)"""
    args = [room_id, start, end]
    if exclude:
        sql += " AND id!=?"
        args.append(exclude)
    with connect() as con:
        return con.execute(sql, args).fetchone()[0] > 0

class HotelDialog(QDialog):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(390)
        self.form = QFormLayout(self)
        self.buttons = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
        self.buttons.addStretch()
        self.buttons.addWidget(self.cancel_btn)
        self.buttons.addWidget(self.save_btn)
        self.form.addRow(self.buttons)

class HotelWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Haven | Intelligent Hotel Management")
        self.resize(1320, 820)
        self.setMinimumSize(1050, 680)
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.tabs.addTab(self.dashboard_page(), "  Overview  ")
        self.tabs.addTab(self.guests_page(), "  Guests  ")
        self.tabs.addTab(self.rooms_page(), "  Rooms  ")
        self.tabs.addTab(self.bookings_page(), "  Reservations  ")
        self.tabs.addTab(self.analytics_page(), "  Analytics  ")
        self.tabs.addTab(self.assistant_page(), "  Smart Assistant  ")
        self.tabs.addTab(self.recommend_page(), "  Room Finder  ")
        self.statusBar().showMessage("Demo workspace • Local database • All amounts in INR")
        self.refresh_all()

    def page(self):
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(24,22,24,22)
        l.setSpacing(14)
        return w,l

    def heading(self, layout, title, subtitle):
        h = QLabel(title); h.setObjectName("PageTitle")
        s = QLabel(subtitle); s.setObjectName("Subtitle")
        layout.addWidget(h); layout.addWidget(s)

    def card(self, title, value, hint=""):
        f = QFrame(); f.setObjectName("MetricCard")
        l = QVBoxLayout(f)
        t=QLabel(title); t.setObjectName("MetricLabel")
        v=QLabel(value); v.setObjectName("MetricValue")
        h=QLabel(hint); h.setObjectName("MetricHint")
        l.addWidget(t); l.addWidget(v); l.addWidget(h)
        return f

    def table(self, headers):
        t=QTableWidget(0,len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.setAlternatingRowColors(True)
        t.verticalHeader().setVisible(False)
        return t

    def fill(self, table, rows):
        table.setRowCount(len(rows))
        for r,row in enumerate(rows):
            for c,val in enumerate(row):
                item=QTableWidgetItem(str(val if val is not None else ""))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                table.setItem(r,c,item)

    def dashboard_page(self):
        w,l=self.page()
        self.heading(l,"Good day, Manager","A live snapshot of your hotel operations.")
        self.metrics=QGridLayout(); self.metrics.setSpacing(12)
        l.addLayout(self.metrics)
        bar=QHBoxLayout()
        label=QLabel("Recent reservations"); label.setObjectName("SectionTitle")
        bar.addWidget(label); bar.addStretch()
        b=QPushButton("＋ New reservation"); b.clicked.connect(self.new_booking); bar.addWidget(b)
        l.addLayout(bar)
        self.recent=self.table(["Booking","Guest","Room","Check-in","Check-out","Total","Status"])
        l.addWidget(self.recent)
        note=QLabel("Demo data is preloaded. Add, edit and test records freely; the local database keeps your changes.")
        note.setObjectName("InfoNote"); l.addWidget(note)
        return w

    def guests_page(self):
        w,l=self.page(); self.heading(l,"Guest directory","Manage guest profiles and contact information.")
        row=QHBoxLayout(); self.guest_search=QLineEdit(); self.guest_search.setPlaceholderText("Search by guest name or phone…")
        self.guest_search.textChanged.connect(self.load_guests); row.addWidget(self.guest_search)
        for label,fn in [("＋ Add guest",self.add_guest),("Edit selected",self.edit_guest),("Delete selected",self.delete_guest),("Export CSV",lambda:self.export_table(self.guests,"guests.csv"))]:
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        l.addLayout(row); self.guests=self.table(["ID","Guest name","Phone","Email","Address"]); l.addWidget(self.guests)
        return w

    def rooms_page(self):
        w,l=self.page(); self.heading(l,"Room inventory","Room categories, capacity, facilities and nightly rates.")
        row=QHBoxLayout()
        for label,fn in [("＋ Add room",self.add_room),("Edit selected",self.edit_room),("Delete selected",self.delete_room)]:
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        row.addStretch(); l.addLayout(row)
        self.rooms=self.table(["ID","Room","Category","Capacity","Nightly rate","Facilities","Availability today"]); l.addWidget(self.rooms)
        return w

    def bookings_page(self):
        w,l=self.page(); self.heading(l,"Reservations & stays","Create reservations and manage check-in, check-out and billing.")
        row=QHBoxLayout()
        self.booking_filter=QComboBox(); self.booking_filter.addItems(["All bookings","Reserved","Checked-in","Checked-out"])
        self.booking_filter.currentTextChanged.connect(self.load_bookings); row.addWidget(self.booking_filter)
        for label,fn in [("＋ New reservation",self.new_booking),("Check in",self.check_in),("Check out",self.check_out),("Record payment",self.payment),("Invoice / details",self.invoice)]:
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        l.addLayout(row); self.bookings=self.table(["ID","Guest","Room","Check-in","Check-out","Guests","Total","Status"]); l.addWidget(self.bookings)
        return w

    def analytics_page(self):
        w,l=self.page(); self.heading(l,"Hotel analytics","A quick view of revenue, occupancy and booking performance.")
        self.analytics_metrics=QGridLayout(); self.analytics_metrics.setSpacing(12); l.addLayout(self.analytics_metrics)
        self.analytics_text=QTextEdit(); self.analytics_text.setReadOnly(True); self.analytics_text.setMinimumHeight(300); l.addWidget(self.analytics_text)
        b=QPushButton("Export reservations to CSV"); b.clicked.connect(lambda:self.export_table(self.bookings,"hotel_reservations.csv")); l.addWidget(b,alignment=Qt.AlignLeft)
        return w

    def assistant_page(self):
        w,l=self.page(); self.heading(l,"Smart hotel assistant","Ask questions about the demo database. Answers are calculated from your records.")
        self.assistant_output=QTextEdit(); self.assistant_output.setReadOnly(True); self.assistant_output.setPlaceholderText("Your hotel insights will appear here…")
        l.addWidget(self.assistant_output)
        row=QHBoxLayout(); self.question=QLineEdit(); self.question.setPlaceholderText("Try: How many rooms are occupied?  •  What is total revenue?  •  Who checks out today?")
        self.question.returnPressed.connect(self.ask_assistant); row.addWidget(self.question)
        b=QPushButton("Ask"); b.clicked.connect(self.ask_assistant); row.addWidget(b); l.addLayout(row)
        return w

    def recommend_page(self):
        w,l=self.page(); self.heading(l,"Intelligent room finder","Find available rooms that match a guest's budget, group size and stay dates.")
        form=QGridLayout()
        self.rec_in=QDateEdit(); self.rec_in.setCalendarPopup(True); self.rec_in.setDate(date.today()+timedelta(days=1))
        self.rec_out=QDateEdit(); self.rec_out.setCalendarPopup(True); self.rec_out.setDate(date.today()+timedelta(days=3))
        self.rec_people=QSpinBox(); self.rec_people.setRange(1,10); self.rec_people.setValue(2)
        self.rec_budget=QDoubleSpinBox(); self.rec_budget.setRange(500,100000); self.rec_budget.setValue(4500); self.rec_budget.setPrefix("₹ ")
        self.rec_category=QComboBox(); self.rec_category.addItems(["Any category","Standard","Deluxe","Executive","Suite"])
        form.addWidget(QLabel("Check-in"),0,0); form.addWidget(self.rec_in,0,1)
        form.addWidget(QLabel("Check-out"),0,2); form.addWidget(self.rec_out,0,3)
        form.addWidget(QLabel("Guests"),1,0); form.addWidget(self.rec_people,1,1)
        form.addWidget(QLabel("Maximum nightly budget"),1,2); form.addWidget(self.rec_budget,1,3)
        form.addWidget(QLabel("Preferred category"),2,0); form.addWidget(self.rec_category,2,1)
        l.addLayout(form)
        b=QPushButton("Find recommended rooms"); b.clicked.connect(self.find_rooms); l.addWidget(b,alignment=Qt.AlignLeft)
        self.recommendations=self.table(["Room","Category","Capacity","Nightly rate","Facilities","Why it matches"]); l.addWidget(self.recommendations)
        return w

    def selected_id(self, table):
        rows=table.selectionModel().selectedRows()
        if not rows: return None
        return int(table.item(rows[0].row(),0).text())

    def refresh_all(self):
        self.load_dashboard(); self.load_guests(); self.load_rooms(); self.load_bookings(); self.load_analytics()

    def load_dashboard(self):
        with connect() as con:
            rooms=con.execute("SELECT COUNT(*) FROM rooms WHERE active=1").fetchone()[0]
            occupied=con.execute("SELECT COUNT(DISTINCT room_id) FROM bookings WHERE status='Checked-in'").fetchone()[0]
            guests=con.execute("SELECT COUNT(*) FROM guests").fetchone()[0]
            revenue=con.execute("SELECT COALESCE(SUM(amount),0) FROM payments").fetchone()[0]
            upcoming=con.execute("SELECT COUNT(*) FROM bookings WHERE status='Reserved'").fetchone()[0]
            rows=con.execute("""SELECT b.id,g.name,r.room_no,b.check_in,b.check_out,b.total,b.status
                FROM bookings b JOIN guests g ON g.id=b.guest_id JOIN rooms r ON r.id=b.room_id
                ORDER BY b.id DESC LIMIT 8""").fetchall()
        while self.metrics.count():
            item=self.metrics.takeAt(0); item.widget().deleteLater()
        vals=[("Active rooms",str(rooms),"Rooms in inventory"),("Occupied now",str(occupied),f"{max(0,rooms-occupied)} rooms currently free"),
              ("Registered guests",str(guests),"Guest profiles"),("Payments received",money(revenue),"Recorded payments"),("Upcoming bookings",str(upcoming),"Awaiting check-in")]
        for i,v in enumerate(vals): self.metrics.addWidget(self.card(*v),i//3,i%3)
        self.fill(self.recent,[[f"BK-{r['id']:04d}",r["name"],r["room_no"],r["check_in"],r["check_out"],money(r["total"]),r["status"]] for r in rows])

    def load_guests(self):
        if not hasattr(self,"guests"): return
        q=self.guest_search.text().strip() if hasattr(self,"guest_search") else ""
        with connect() as con:
            rows=con.execute("SELECT * FROM guests WHERE name LIKE ? OR phone LIKE ? ORDER BY id DESC",(f"%{q}%",f"%{q}%")).fetchall()
        self.fill(self.guests,[[r["id"],r["name"],r["phone"],r["email"],r["address"]] for r in rows])

    def load_rooms(self):
        if not hasattr(self,"rooms"): return
        today=date.today().isoformat()
        with connect() as con:
            rows=con.execute("SELECT * FROM rooms WHERE active=1 ORDER BY room_no").fetchall()
        data=[]
        for r in rows:
            busy=overlaps(r["id"],today,(date.today()+timedelta(days=1)).isoformat())
            data.append([r["id"],r["room_no"],r["category"],r["capacity"],money(r["price"]),r["facilities"],"Occupied" if busy else "Available"])
        self.fill(self.rooms,data)

    def load_bookings(self):
        if not hasattr(self,"bookings"): return
        filt=self.booking_filter.currentText() if hasattr(self,"booking_filter") else "All bookings"
        with connect() as con:
            sql="""SELECT b.*,g.name,r.room_no FROM bookings b JOIN guests g ON g.id=b.guest_id JOIN rooms r ON r.id=b.room_id"""
            args=[]
            if filt!="All bookings": sql+=" WHERE b.status=?"; args.append(filt)
            rows=con.execute(sql+" ORDER BY b.check_in DESC",args).fetchall()
        self.fill(self.bookings,[[r["id"],r["name"],r["room_no"],r["check_in"],r["check_out"],r["guests"],money(r["total"]),r["status"]] for r in rows])

    def load_analytics(self):
        if not hasattr(self,"analytics_text"): return
        with connect() as con:
            rev=con.execute("SELECT COALESCE(SUM(amount),0) FROM payments").fetchone()[0]
            booking_count=con.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
            checked=con.execute("SELECT COUNT(*) FROM bookings WHERE status='Checked-in'").fetchone()[0]
            bycat=con.execute("""SELECT r.category,COUNT(b.id),COALESCE(SUM(b.total),0)
                FROM rooms r LEFT JOIN bookings b ON b.room_id=r.id GROUP BY r.category ORDER BY COUNT(b.id) DESC""").fetchall()
            monthly=con.execute("""SELECT substr(p.paid_on,1,7) month,SUM(p.amount) revenue FROM payments p
                GROUP BY month ORDER BY month DESC LIMIT 6""").fetchall()
        while self.analytics_metrics.count():
            it=self.analytics_metrics.takeAt(0); it.widget().deleteLater()
        for i,v in enumerate([("Recorded revenue",money(rev),"From payments entered"),("Total bookings",str(booking_count),"All reservation statuses"),("Current check-ins",str(checked),"Guests staying now")]):
            self.analytics_metrics.addWidget(self.card(*v),0,i)
        lines=["ROOM CATEGORY PERFORMANCE","Category                 Bookings          Booking value","-"*58]
        for r in bycat: lines.append(f"{r[0]:<24} {r[1]:<16} {money(r[2])}")
        lines += ["","RECENT PAYMENT MONTHS","Month                     Revenue","-"*38]
        for r in monthly: lines.append(f"{r['month']:<25} {money(r['revenue'])}")
        lines += ["","Note: Revenue here means payments actually recorded, not the total value of all future reservations."]
        self.analytics_text.setPlainText("\n".join(lines))

    def add_guest(self):
        d=HotelDialog("Add guest",self); name=QLineEdit(); phone=QLineEdit(); email=QLineEdit(); address=QLineEdit()
        for lab,w in [("Full name",name),("Phone",phone),("Email",email),("Address",address)]: d.form.insertRow(d.form.rowCount()-1,lab,w)
        if d.exec() and name.text().strip():
            with connect() as con: con.execute("INSERT INTO guests(name,phone,email,address) VALUES(?,?,?,?)",(name.text().strip(),phone.text(),email.text(),address.text()))
            self.refresh_all()

    def edit_guest(self):
        gid=self.selected_id(self.guests)
        if not gid: return QMessageBox.information(self,"Select a guest","Choose a guest record first.")
        with connect() as con: r=con.execute("SELECT * FROM guests WHERE id=?",(gid,)).fetchone()
        d=HotelDialog("Edit guest",self); fields=[QLineEdit(r[k] or "") for k in ("name","phone","email","address")]
        for lab,w in zip(("Full name","Phone","Email","Address"),fields): d.form.insertRow(d.form.rowCount()-1,lab,w)
        if d.exec():
            with connect() as con: con.execute("UPDATE guests SET name=?,phone=?,email=?,address=? WHERE id=?",(*[x.text() for x in fields],gid))
            self.refresh_all()

    def delete_guest(self):
        gid=self.selected_id(self.guests)
        if not gid: return QMessageBox.information(self,"Select a guest","Choose a guest record first.")
        if QMessageBox.question(self,"Delete guest","Delete this guest profile? Linked bookings may prevent deletion.")==QMessageBox.Yes:
            try:
                with connect() as con: con.execute("DELETE FROM guests WHERE id=?",(gid,))
            except sqlite3.IntegrityError: QMessageBox.warning(self,"Cannot delete","This guest has booking history. Keep the profile for record integrity.")
            self.refresh_all()

    def add_room(self):
        d=HotelDialog("Add room",self); no=QLineEdit(); cat=QComboBox(); cat.addItems(["Standard","Deluxe","Executive","Suite"])
        cap=QSpinBox(); cap.setRange(1,10); price=QDoubleSpinBox(); price.setRange(100,100000); price.setPrefix("₹ "); fac=QLineEdit()
        for lab,w in [("Room number",no),("Category",cat),("Capacity",cap),("Nightly rate",price),("Facilities",fac)]: d.form.insertRow(d.form.rowCount()-1,lab,w)
        if d.exec() and no.text().strip():
            try:
                with connect() as con: con.execute("INSERT INTO rooms(room_no,category,capacity,price,facilities) VALUES(?,?,?,?,?)",(no.text(),cat.currentText(),cap.value(),price.value(),fac.text()))
                self.refresh_all()
            except sqlite3.IntegrityError: QMessageBox.warning(self,"Duplicate room","That room number already exists.")

    def edit_room(self):
        rid=self.selected_id(self.rooms)
        if not rid: return QMessageBox.information(self,"Select a room","Choose a room first.")
        with connect() as con: r=con.execute("SELECT * FROM rooms WHERE id=?",(rid,)).fetchone()
        d=HotelDialog("Edit room",self); no=QLineEdit(r["room_no"]); cat=QComboBox(); cat.addItems(["Standard","Deluxe","Executive","Suite"]); cat.setCurrentText(r["category"])
        cap=QSpinBox(); cap.setRange(1,10); cap.setValue(r["capacity"]); price=QDoubleSpinBox(); price.setRange(100,100000); price.setValue(r["price"]); fac=QLineEdit(r["facilities"] or "")
        for lab,w in [("Room number",no),("Category",cat),("Capacity",cap),("Nightly rate",price),("Facilities",fac)]: d.form.insertRow(d.form.rowCount()-1,lab,w)
        if d.exec():
            with connect() as con: con.execute("UPDATE rooms SET room_no=?,category=?,capacity=?,price=?,facilities=? WHERE id=?",(no.text(),cat.currentText(),cap.value(),price.value(),fac.text(),rid))
            self.refresh_all()

    def delete_room(self):
        rid=self.selected_id(self.rooms)
        if not rid: return QMessageBox.information(self,"Select a room","Choose a room first.")
        if QMessageBox.question(self,"Delete room","Remove this room from active inventory?") == QMessageBox.Yes:
            with connect() as con: con.execute("UPDATE rooms SET active=0 WHERE id=?",(rid,))
            self.refresh_all()

    def new_booking(self):
        d=HotelDialog("Create reservation",self)
        guest=QComboBox(); room=QComboBox()
        with connect() as con:
            gs=con.execute("SELECT id,name FROM guests ORDER BY name").fetchall()
            rs=con.execute("SELECT id,room_no,category,price,capacity FROM rooms WHERE active=1 ORDER BY room_no").fetchall()
        for g in gs: guest.addItem(g["name"],g["id"])
        for r in rs: room.addItem(f"{r['room_no']} • {r['category']} • {money(r['price'])}/night • {r['capacity']} guests",r["id"])
        cin=QDateEdit(); cin.setCalendarPopup(True); cin.setDate(date.today()+timedelta(days=1))
        cout=QDateEdit(); cout.setCalendarPopup(True); cout.setDate(date.today()+timedelta(days=3))
        people=QSpinBox(); people.setRange(1,10); people.setValue(2)
        for lab,w in [("Guest",guest),("Room",room),("Check-in",cin),("Check-out",cout),("Number of guests",people)]: d.form.insertRow(d.form.rowCount()-1,lab,w)
        if d.exec():
            start=cin.date().toPython(); end=cout.date().toPython(); rid=room.currentData()
            if end<=start: return QMessageBox.warning(self,"Invalid dates","Check-out must be after check-in.")
            with connect() as con: rr=con.execute("SELECT price,capacity FROM rooms WHERE id=?",(rid,)).fetchone()
            if people.value()>rr["capacity"]: return QMessageBox.warning(self,"Capacity exceeded",f"This room supports up to {rr['capacity']} guests.")
            if overlaps(rid,start.isoformat(),end.isoformat()): return QMessageBox.warning(self,"Room unavailable","This room already has an overlapping reservation.")
            total=(end-start).days*rr["price"]
            with connect() as con:
                con.execute("INSERT INTO bookings(guest_id,room_id,check_in,check_out,guests,total,status) VALUES(?,?,?,?,?,?,?)",
                            (guest.currentData(),rid,start.isoformat(),end.isoformat(),people.value(),total,"Reserved"))
            self.refresh_all()
            QMessageBox.information(self,"Reservation created",f"Reservation saved. Total room charge: {money(total)}")

    def check_in(self):
        self.change_status("Reserved","Checked-in","Guest checked in successfully.")
    def check_out(self):
        self.change_status("Checked-in","Checked-out","Guest checked out successfully.")
    def change_status(self, old, new, msg):
        bid=self.selected_id(self.bookings)
        if not bid: return QMessageBox.information(self,"Select a booking","Choose a reservation first.")
        with connect() as con: r=con.execute("SELECT status FROM bookings WHERE id=?",(bid,)).fetchone()
        if r["status"]!=old: return QMessageBox.warning(self,"Status not allowed",f"Only '{old}' bookings can be changed to '{new}'.")
        with connect() as con: con.execute("UPDATE bookings SET status=? WHERE id=?",(new,bid))
        self.refresh_all(); QMessageBox.information(self,new,msg)

    def payment(self):
        bid=self.selected_id(self.bookings)
        if not bid: return QMessageBox.information(self,"Select a booking","Choose a reservation first.")
        with connect() as con:
            r=con.execute("SELECT total,(SELECT COALESCE(SUM(amount),0) FROM payments WHERE booking_id=?) paid FROM bookings WHERE id=?",(bid,bid)).fetchone()
        due=max(0,r["total"]-r["paid"])
        if due<=0: return QMessageBox.information(self,"No balance","This booking is fully paid.")
        d=HotelDialog("Record payment",self); amount=QDoubleSpinBox(); amount.setRange(1,due); amount.setValue(due); amount.setPrefix("₹ ")
        method=QComboBox(); method.addItems(["UPI","Cash","Card","Bank transfer"])
        d.form.insertRow(0,"Amount",amount); d.form.insertRow(1,"Method",method)
        if d.exec():
            with connect() as con: con.execute("INSERT INTO payments(booking_id,amount,method,paid_on) VALUES(?,?,?,?)",(bid,amount.value(),method.currentText(),date.today().isoformat()))
            self.refresh_all()

    def invoice(self):
        bid=self.selected_id(self.bookings)
        if not bid: return QMessageBox.information(self,"Select a booking","Choose a reservation first.")
        with connect() as con:
            r=con.execute("""SELECT b.*,g.name,g.phone,g.email,rm.room_no,rm.category,rm.price
                FROM bookings b JOIN guests g ON g.id=b.guest_id JOIN rooms rm ON rm.id=b.room_id WHERE b.id=?""",(bid,)).fetchone()
            paid=con.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE booking_id=?",(bid,)).fetchone()[0]
        nights=(date.fromisoformat(r["check_out"])-date.fromisoformat(r["check_in"])).days
        QMessageBox.information(self,f"Invoice BK-{bid:04d}",
            f"HAVEN HOTEL • TAX INVOICE / PRO FORMA\n\nBooking: BK-{bid:04d}\nGuest: {r['name']}\nPhone: {r['phone']}\nRoom: {r['room_no']} ({r['category']})\nStay: {r['check_in']} to {r['check_out']} ({nights} nights)\nRate: {money(r['price'])} / night\n\nRoom total: {money(r['total'])}\nPaid: {money(paid)}\nBalance: {money(max(0,r['total']-paid))}\nStatus: {r['status']}\n\nDemo invoice • Not a tax-compliant GST invoice")

    def export_table(self, table, default):
        path,_=QFileDialog.getSaveFileName(self,"Export CSV",str(BASE/default),"CSV files (*.csv)")
        if not path: return
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            wr=csv.writer(f); wr.writerow([table.horizontalHeaderItem(c).text() for c in range(table.columnCount())])
            for r in range(table.rowCount()): wr.writerow([table.item(r,c).text() if table.item(r,c) else "" for c in range(table.columnCount())])
        QMessageBox.information(self,"Export complete",f"CSV saved to:\n{path}")

    def ask_assistant(self):
        q=self.question.text().strip().lower()
        if not q: return
        answer="I can answer questions about occupancy, available rooms, today's arrivals/check-outs, revenue, popular room categories and booking counts."
        today=date.today().isoformat()
        with connect() as con:
            if "revenue" in q or "payment" in q:
                v=con.execute("SELECT COALESCE(SUM(amount),0) FROM payments").fetchone()[0]; answer=f"Recorded payments total {money(v)}. This includes only payments entered in the system."
            elif "occupied" in q or "check-in" in q or "checked in" in q:
                rows=con.execute("SELECT COUNT(*) FROM bookings WHERE status='Checked-in'").fetchone()[0]
                answer=f"There are currently {rows} checked-in room(s)."
            elif "available" in q or "free room" in q:
                rooms=con.execute("SELECT id,room_no FROM rooms WHERE active=1").fetchall()
                free=[r["room_no"] for r in rooms if not overlaps(r["id"],today,(date.today()+timedelta(days=1)).isoformat())]
                answer=f"{len(free)} room(s) are available for tonight: {', '.join(free) if free else 'none'}."
            elif "check out today" in q or "checkout today" in q or "depart" in q:
                rows=con.execute("SELECT g.name,r.room_no FROM bookings b JOIN guests g ON g.id=b.guest_id JOIN rooms r ON r.id=b.room_id WHERE b.check_out=? AND b.status='Checked-in'",(today,)).fetchall()
                answer="Today's scheduled check-outs: "+(", ".join(f"{r['name']} (room {r['room_no']})" for r in rows) if rows else "No checked-in guests are scheduled to check out today.")
            elif "arrival" in q or "check in today" in q:
                rows=con.execute("SELECT g.name,r.room_no FROM bookings b JOIN guests g ON g.id=b.guest_id JOIN rooms r ON r.id=b.room_id WHERE b.check_in=? AND b.status='Reserved'",(today,)).fetchall()
                answer="Today's arrivals: "+(", ".join(f"{r['name']} (room {r['room_no']})" for r in rows) if rows else "No arrivals are scheduled today.")
            elif "popular" in q or "category" in q:
                r=con.execute("SELECT rm.category,COUNT(*) n FROM bookings b JOIN rooms rm ON rm.id=b.room_id GROUP BY rm.category ORDER BY n DESC LIMIT 1").fetchone()
                answer=f"The most-booked room category in the current sample data is {r['category']} ({r['n']} booking(s))." if r else "There are no bookings yet."
            elif "booking" in q or "reservation" in q:
                n=con.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]; answer=f"There are {n} reservation records in the database."
        self.assistant_output.append(f"You: {self.question.text()}\nAssistant: {answer}\n")
        self.question.clear()

    def find_rooms(self):
        start=self.rec_in.date().toPython(); end=self.rec_out.date().toPython()
        if end<=start: return QMessageBox.warning(self,"Invalid dates","Check-out must be after check-in.")
        people=self.rec_people.value(); budget=self.rec_budget.value(); category=self.rec_category.currentText()
        with connect() as con: rooms=con.execute("SELECT * FROM rooms WHERE active=1 AND capacity>=? ORDER BY price",(people,)).fetchall()
        found=[]
        for r in rooms:
            if category!="Any category" and r["category"]!=category: continue
            if r["price"]>budget or overlaps(r["id"],start.isoformat(),end.isoformat()): continue
            found.append([r["room_no"],r["category"],r["capacity"],money(r["price"]),r["facilities"],"Within budget • fits group • available"])
        self.fill(self.recommendations,found)
        if not found: QMessageBox.information(self,"No matches","No room matches all selected conditions. Try a higher budget or another category.")

def apply_style(app):
    app.setStyleSheet("""
    QWidget { background:#f4f6fa; color:#1d2939; font-family:'Segoe UI'; font-size:13px; }
    QMainWindow { background:#f4f6fa; }
    QTabWidget::pane { border:0; background:#f4f6fa; }
    QTabBar::tab { background:#e9edf5; color:#526078; padding:13px 18px; margin-right:4px; border-radius:7px; font-weight:600; }
    QTabBar::tab:selected { background:#172b4d; color:white; }
    QLabel#PageTitle { font-size:27px; font-weight:700; color:#14213d; }
    QLabel#Subtitle { color:#69778c; font-size:13px; padding-bottom:8px; }
    QLabel#SectionTitle { font-size:17px; font-weight:700; color:#172b4d; }
    QFrame#MetricCard { background:white; border:1px solid #e4e9f1; border-radius:12px; }
    QLabel#MetricLabel { color:#718096; font-size:12px; font-weight:600; }
    QLabel#MetricValue { color:#172b4d; font-size:25px; font-weight:700; padding:3px 0; }
    QLabel#MetricHint { color:#8290a5; font-size:11px; }
    QLabel#InfoNote { background:#eaf1ff; color:#35527f; padding:12px; border-radius:8px; }
    QPushButton { background:#244a78; color:white; border:0; border-radius:7px; padding:10px 14px; font-weight:600; }
    QPushButton:hover { background:#18395f; }
    QLineEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox, QTextEdit {
        background:white; border:1px solid #d9e0ea; border-radius:7px; padding:9px; selection-background-color:#244a78;
    }
    QTableWidget { background:white; border:1px solid #e3e8ef; border-radius:9px; gridline-color:#edf0f5; alternate-background-color:#f8faff; }
    QHeaderView::section { background:#eaf0f7; color:#34445d; padding:11px; border:0; font-weight:700; }
    QStatusBar { background:#172b4d; color:#dce6f5; }
    QDialog { background:#f4f6fa; }
    """)

def main():
    init_db()
    app=QApplication(sys.argv); app.setApplicationName("Haven Hotel Management")
    apply_style(app)
    win=HotelWindow(); win.show()
    sys.exit(app.exec())

if __name__=="__main__": main()
