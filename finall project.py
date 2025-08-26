import json
from datetime import datetime
import os
import shutil


DATA_FILE = "data.json"
UPLOAD_DIR = 'uploads'
# ===========================
# بارگذاری داده‌ها از فایل

def load_data():
    defaults = {
        "users": [],
        "requests": [],
        "defenses": [],
        "student": [],
        "professor": [],
        "reviewer": [],
        "manager": []
    }

    # اگر فایل وجود نداشت → ذخیره و برگردوندن پیش‌فرض‌ها
    if not os.path.exists(DATA_FILE):
        defaults["manager"].append({"name": "ben", "manager_code": "0200"})
        save_data(defaults)
        return defaults

    # تلاش برای باز کردن فایل
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError:
        # اگر خراب بود → با پیش‌فرض جایگزین
        defaults["manager"].append({"name": "ben", "manager_code": "0200"})
        save_data(defaults)
        return defaults

    # تضمین اینکه همه کلیدها وجود داشته باشن
    for key, value in defaults.items():
        if key not in data:
            data[key] = value

    # اگر هیچ مدیری ثبت نشده بود → مدیر پیش‌فرض رو اضافه کن
    if not data["manager"]:
        data["manager"].append({"name": "ben", "manager_code": "0200"})
        save_data(data)

    return data

# ذخیره داده‌ها در فایل
def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# ===========================
# کلاس‌ها
class user:
    def __init__(self, code, name, role):
        self.code = code
        self.name = name
        self.role = role  # student, professor, reviewer

class ThesisRequest:
    def __init__(self, student_code, lesson, supervisor):
        self.student_code = student_code
        self.lesson = lesson
        self.supervisor = supervisor
        self.status = "در انتظار تایید"
        self.date = datetime.now().isoformat()

class DefenseRequest:
    def __init__(self, student_code, lesson, supervisor):
        self.student_code = student_code
        self.lesson = lesson
        self.supervisor = supervisor
        self.status = "در انتظار تایید استاد"
        self.date = datetime.now().isoformat()
        self.files = {"pdf": None}
        self.judges = {"internal": None, "external": None}
        self.grade = {"internal": None, "external": None}

# ===========================
# توابع مشترک
# تابع ورود
def login(role, name, code):
    data = load_data()
    role_map = {
       "student": ("student", "student_code"),
       "professor": ("professor", "professor_code"),
       "reviewer": ("reviewer","reviewer_code"),
       "manager": ("manager", "manager_code")
   }
    if role not in role_map:
        print("اطلاعات اشتباه است")
        return False

    group,code_key = role_map[role]

    for a in data[group]:
        if a[code_key] == code and a["name"] == name:
            print("ورود موفق :)")
            return True
    print("کاربر پیدا نشد")
    return False

# ===========================
# توابع دانشجو
def submit_thesis_request(student_code, lesson, supervisor, data):
    request = ThesisRequest(student_code, lesson, supervisor)
    data["requests"].append(request.__dict__)
    save_data(data)
    print("درخواست پایان نامه ثبت شد")

def view_request_status(student_code, data):
    found = False
    for r in data["requests"]:
        if r["student_code"] == student_code:
            print(f"{r['lesson']} : {r['status']}")
            found = True
    if not found:
        print("درخواستی ثبت نشده است.")

def submit_defense_request(student_code, lesson, supervisor, pdf_path, data):
    for r in data["requests"]:
        if r["student_code"] == student_code and r["lesson"]==lesson and r["status"]=="تایید شده":
            if os.path.exists(pdf_path):
                pdf_name = f'{student_code}_{lesson}_thesis.pdf'
                new_file_path = os.path.join(UPLOAD_DIR, pdf_name)
                shutil.copy(pdf_path, new_file_path)
                defense = DefenseRequest(student_code, lesson, supervisor)
                defense.files["pdf"] = new_file_path
                data["defenses"].append(defense.__dict__)
                save_data(data)
                print("درخواست دفاع و فایل pdf ثبت شد")
                return
            else:
                print('فایل pdf پیدا نشد')
    print("پایان نامه هنوز تایید نشده یا وجود ندارد")

# ===========================
# توابع استاد
def approve_thesis(student_code, name, lesson, data):
    for r in data["requests"]:
        if r["student_code"] == student_code and r["lesson"] == lesson and r["name"] == name:
            r["status"] = "تایید شده"
            save_data(data)
            print("درخواست پایان نامه تایید شد")
            return
    print("درخواست پیدا نشد")

def reject_thesis(student_code, lesson, data):
    for r in data["requests"]:
        if r["student_code"] == student_code and r["lesson"] == lesson:
            r["status"] = "رد شده"
            save_data(data)
            print("درخواست پایان نامه رد شد")
            return
    print("درخواست پیدا نشد")

def approve_defense(student_code, internal_judge, external_judge, data):
    for d in data["defenses"]:
        if d["student_code"]==student_code:
            d["status"] = "تایید شده توسط استاد"
            d["judges"]["internal"] = internal_judge
            d["judges"]["external"] = external_judge
            save_data(data)
            print("درخواست دفاع تایید شد و داوران انتخاب شدند")
            return
    print("درخواست دفاع پیدا نشد")

def reject_defense(student_code, data):
    for d in data["defenses"]:
        if d["student_code"]==student_code:
            d["status"] = "رد شده توسط استاد"
            save_data(data)
            print("درخواست دفاع رد شد")
            return
    print("درخواست دفاع پیدا نشد")

# ===========================
# توابع داور
def submit_grade(student_code, internal=None, external=None, data=None):
    for d in data["defenses"]:
        if d["student_code"]==student_code:
            if internal is not None:
                d["grade"]["internal"] = float(internal)
            if external is not None:
                d["grade"]["external"] = float(external)
            save_data(data)
            print("نمره ثبت شد")
            if internal is not None and external is not None:
                final = (internal + external)/2
                print(f'میانگین نمرات دانشو{student_code}: {final}')
            return
    print("درخواست دفاع پیدا نشد")

# ===========================
# آماده‌سازی اولیه داده‌ها
# توابع اضافه کردن دانشجو و استاد و داور و مدیر
# توابع حذف افراد
data = load_data()

def add_student(name, student_code, data):
    print("===========ثبت دانشجو جدید==========")
    for z in data["student"]:
       if z["student_code"]==student_code:
           print("این نام کاربری قبلا ثبت شده!")
           return
    new_user = {
        "name": name,
        "student_code": student_code
    }

    data["student"].append(new_user)
    print(f"student with code {student_code} add!")
    save_data(data)

def add_professor(name, professor_code, data):
    print("===========ثبت استاد جدید========")
    for d in data["professor"]:
        if d["professor_code"]==professor_code:
            print("این نام کاربری قبلا ثبت شده!")
            return

    new_professor = {
        "name": name,
        "professor_code": professor_code
    }

    data["professor"].append(new_professor)
    print(f"professor with code {professor_code} add!")

    save_data(data)

def add_reviewer(name, reviewer_code, data):
    print("===========ثبت داور جدید========")
    for d in data["reviewer"]:
        if d["reviewer_code"]==reviewer_code:
            print("این نام کاربری قبلا ثبت شده!")
            return

    new_reviewer = {
        "name": name,
        "reviewer_code": reviewer_code
    }

    data["reviewer"].append(new_reviewer)
    print(f"reviewer with code {reviewer_code} add!")

    save_data(data)

def add_manager(name, manager_code, data):
    print("===========ثبت مدیر جدید===========")
    for d in data["manager"]:
        if d["manager_code"]==manager_code and d["name"] == name:
            print("این نام کاربری قبلا ثبت شده!")
            return

    new_manager = {
        "name": name,
        "manager_code": manager_code
    }

    data["manager"].append(new_manager)
    print(f"manager with code {manager_code} add!")

    save_data(data)

def delete_student(student_code, data):
    print("===========حذف کاربر==========")
    for q in data["student"]:
        if q["student_code"]==student_code:
            data["student"].remove(q)
            save_data(data)
            print(f"student with code {student_code} delete!")

def delete_professor(professor_code, data):
    print("===========حذف کاربر==========")
    for q in data["professor"]:
        if q["professor_code"]==professor_code:
            data["professor"].remove(q)
            save_data(data)
            print(f"professor with code {professor_code} delete!")

def delete_reviewer(reviewer_code, data):
    print("===========حذف کاربر==========")
    for q in data["reviewer"]:
        if q["reviewer_code"]==reviewer_code:
            data["reviewer"].remove(q)
            save_data(data)
            print(f"reviewer with code {reviewer_code} delete!")

def delete_manager(manager_code, names, data):
    print("===========حذف کاربر==========")
    for q in data["manager"]:
        if q["manager_code"]==manager_code:
            data["manager"].remove(q)
            save_data(data)
            print(f"manager with code {manager_code} delete!")
# ===========================
# منوی متنی اصلی
def main_menu():
    while True:
        data = load_data()
        print("\n==== سامانه پایان نامه ====")
        role = input("نقش خود را وارد کنید (student/professor/reviewer/manager) یا (exit) برای خروج: ").strip()

        if role=="exit":
            print("موفق باشید")
            break
        name = input("نام کاربری را وارد کنید: ").strip()
        code = input("کد کاربر را وارد کنبد: ").strip()

        if login(role, name, code) == False:
            continue

        if role=="student":
            while True:
                print("\n1. ثبت درخواست پایان نامه")
                print("2. مشاهده وضعیت درخواست‌ها")
                print("3. ثبت درخواست دفاع")
                print("4. خروج")
                choice = input("انتخاب شما: ").strip()
                if choice=="1":
                    lesson = input("نام درس: ")
                    supervisor = input("نام استاد راهنما: ")
                    submit_thesis_request(code, lesson, supervisor, data)
                elif choice=="2":
                    view_request_status(code, data)
                elif choice=="3":
                    lesson = input("نام درس: ")
                    supervisor = input("نام استاد راهنما: ")
                    pdf = input("مسیر فایل PDF: ")
                    submit_defense_request(code, lesson, supervisor, pdf, data)
                elif choice=="4":
                    break
                else:
                    print("انتخاب نامعتبر")

        # -----------------------------
        if role == "professor":
            while True:
                print("\n1. تایید درخواست پایان نامه")
                print("2. رد درخواست پایان نامه")
                print("3. تایید دفاع و انتخاب داور")
                print("4. رد درخواست دفاع")
                print("5. خروج")
                choice = input("انتخاب شما: ").strip()
                if choice=="1":
                    student = input("کد دانشجو: ")
                    names = input("نام دانشجو: ")
                    lesson = input("نام درس: ")
                    approve_thesis(student, names, lesson, data)
                elif choice=="2":
                    student = input("کد دانشجو: ")
                    lesson = input("نام درس: ")
                    reject_thesis(student, lesson, data)
                elif choice=="3":
                    student = input("کد دانشجو: ")
                    internal = input("داور داخلی: ")
                    external = input("داور خارجی: ")
                    approve_defense(student, internal, external, data)
                elif choice=="4":
                    student = input("کد دانشجو: ")
                    reject_defense(student, data)
                elif choice=="5":
                    break
                else:
                    print("انتخاب نامعتبر")
                # -----------------------------
        elif role == "reviewer":
            while True:
                print("\n1. ثبت نمره")
                print("2. خروج")
                choice = input("انتخاب شما: ").strip()
                if choice == "1":
                    student_code = input("کد دانشجو: ").strip()
                    for v in data["student"]:
                        if v["student_code"] == student_code:
                            internal_input = input("نمره داخلی (یا خالی): ").strip()
                            external_input = input("نمره خارجی (یا خالی): ").strip()
                            submit_grade(student_code,internal_input,external_input,data)

                elif choice == "2":
                    break
                else:
                    print("انتخاب نامعتبر")
                # ----------------------------
        elif role == "manager":
            while True:
                print("\n 1. اضافه کردن دانشجو")
                print("2.اضافه کردن استاد")
                print("3.اضافه کردن داور")
                print("4.اضافه کردن مدیر")
                print("5.حذف کاربر")
                print("6. خروج")
                choice = input("انتخاب شما: ").strip()
                if choice == "1":
                    name = input("لطفا نام کاربری شخص را وارد کنید: ").strip()
                    students_code = input(" لطفا کد دانشجویی شخص را وارد کنید:").strip()
                    add_student(name, students_code, data)
                elif choice == "2":
                    name = input("لطفا نام کابری استاد را وارد کنید: ").strip()
                    professor_code = input("لطفا کد استاد را وارد کنید:").strip()
                    add_professor(name, professor_code, data)
                elif choice == "3":
                    name = input("لطفا نام کابری داور را وارد کنید: ").strip()
                    reviewer_code = input("لطفا کد داور را وارد کنید:").strip()
                    add_reviewer(name, reviewer_code, data)
                elif choice == "4":
                    name = input("لطفا نام کابری مدیر را وارد کنید: ").strip()
                    manager_code = input("لطفا کد مدیر را وارد کنید:").strip()
                    add_manager(name, manager_code, data)
                elif choice == "5":
                    confirm= input("ایا از حذف کاربر اطمینان دارید؟(yes/no)").strip().lower()
                    if confirm == "yes":
                        who = input("چه نقشی را می خوایید حذف کنید(student/professor/reviewer/manager): ")
                        code = input(" کد شخص را وارد کنید: ")
                        if who == "student":
                            delete_student(code, data)
                        elif who == "professor":
                            delete_professor(code, data)
                        elif who =="reviewer":
                            delete_reviewer(code, data)
                        elif who == "manager":
                            names = input("نام کاربری مدیر را وارد کنید: ")
                            delete_manager(code, names, data)
                        elif confirm == "no":
                            print("حذف کاربر لغو شد")
                        else:
                            print("انتخاب نامعتبر!")
                elif choice == "6":
                    break
                else:
                    print("انتخاب نامعتبر")


# اجرای برنامه
main_menu()
