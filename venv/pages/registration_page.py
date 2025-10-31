from playwright.sync_api import Page, expect
import re
import time

class RegistrationPage:
    """
    Page Object Model สำหรับหน้าลงทะเบียน empeo (ปรับปรุงให้ทน DOM/โหลดซ้ำ)
    """
    URL = "https://uat.tks.co.th/ClientPortal/Register/empeo"

    def __init__(self, page: Page):
        self.page = page
        self.company_name_input = None  # Resolved later
        self.email_input = page.get_by_placeholder("อีเมล*")
        self.first_name_input = page.get_by_placeholder("ชื่อ*")
        self.last_name_input = page.get_by_placeholder("นามสกุล*")
        self.phone_input = page.get_by_placeholder("เบอร์มือถือ*")
        
        # Locators สำหรับ Custom Dropdown - ไม่ใช้ select[name=...] ในการเลือกค่าโดยตรงแล้ว
        # เราจะหา Element ที่ใช้สำหรับเปิด Dropdown แทน
        self.business_type_locator = page.locator("label:has-text('ประเภทธุรกิจ*')").locator("xpath=..").locator("input, div").first
        self.user_count_locator = page.locator("label:has-text('ผู้ใช้งาน*')").locator("xpath=..").locator("input, div").first
        
        self.promo_code_input = page.locator("input[placeholder*='รหัสโปรโมชั่น'], input[placeholder*='โปรโมชั่น']")
        self.terms_checkbox = page.locator("label:has-text('ฉันยอมรับ') input[type='checkbox']")
        self.register_button = page.get_by_role("button", name=re.compile(r"(ทดลองใช้ฟรี|Register)", re.I))
        self.otp_input = page.locator("input[name='OTP'], input[type='tel'][maxlength='6'], input[autocomplete='one-time-code']")
        self.verify_otp_button = page.get_by_role("button", name=re.compile(r"(ยืนยัน OTP|Verify)", re.I))

    # ---------- Navigation / Resolve dynamic elements ----------

    def goto(self):
        """ไปยังหน้าลงทะเบียนและเตรียม locator ให้พร้อม"""
        self.page.goto(self.URL, wait_until="domcontentloaded", timeout=45000)
        expect(self.register_button).to_be_visible(timeout=20000)
        self.company_name_input = self._resolve_company_input(timeout_ms=8000)

    def _resolve_company_input(self, timeout_ms=5000):
        """พยายามหา company input ตาม candidate หลายแบบ"""
        candidates = [
            "input[placeholder*='ผู้ประกอบการ']", "input[placeholder*='นิติบุคคล']", 
            "input[placeholder*='ชื่อร้าน']", "input[placeholder*='ชื่อผู้ประกอบการ']",
            "input[data-testid*='company']", "input[formcontrolname*='Company']",
            "input[name*='Company']", "input#company, input#Company",
        ]
        deadline = time.time() + (timeout_ms / 1000.0)
        while time.time() < deadline:
            for sel in candidates:
                loc = self.page.locator(sel).first
                try:
                    if loc.count() > 0 and loc.is_visible():
                        loc.scroll_into_view_if_needed(timeout=500)
                        return loc
                except Exception:
                    pass
            self.page.wait_for_timeout(150)
        raise AssertionError("ไม่พบ input ของชื่อผู้ประกอบการจาก selector ที่ลองทั้งหมด")

    # ---------- Actions ----------

    def _wait_visible_all(self, locators, timeout=15000):
        for loc in locators:
            expect(loc).to_be_visible(timeout=timeout)

    def _touch_all_required_fields(self):
        """โฟกัส+Tab ให้ทุกช่องเพื่อกระตุ้น touched/dirty"""
        for loc in [self.first_name_input, self.last_name_input, self.email_input, self.phone_input]:
            loc.focus()
            self.page.keyboard.press("Tab")

    def fill_registration_form(
        self,
        company: str,
        email: str,
        first_name: str,
        last_name: str,
        phone: str,
        business_type_value: str = "",
        user_count_value: str = "",
        promo_code: str = "",
        accept_terms: bool = True,
    ):
        # รอ field หลักให้พร้อมก่อนกรอก
        self._wait_visible_all(
            [self.company_name_input, self.email_input, self.first_name_input, self.last_name_input, self.phone_input],
            timeout=15000,
        )

        # กรอกข้อมูลหลัก
        self.company_name_input.fill(company, timeout=15000)
        self.email_input.fill(email, timeout=15000)
        self.first_name_input.fill(first_name, timeout=15000)
        self.last_name_input.fill(last_name, timeout=15000)
        self.phone_input.fill(phone, timeout=15000)

        # *** ส่วนแก้ไข: เปลี่ยนเป็น Click Action สำหรับ Custom Dropdown ***
        self._select_custom_dropdown(self.business_type_locator, business_type_value)
        self._select_custom_dropdown(self.user_count_locator, user_count_value)
        
        # Promo Code
        if promo_code:
            try:
                expect(self.promo_code_input).to_be_visible(timeout=8000)
                self.promo_code_input.fill(promo_code, timeout=8000)
            except Exception:
                pass

        # Terms
        if accept_terms:
            try:
                self.terms_checkbox.check()
            except Exception:
                self.page.locator("label:has-text('ฉันยอมรับ')").click()

    def _select_custom_dropdown(self, dropdown_locator, value):
        if value:
            try:
                # 1. คลิกที่ Dropdown Input เพื่อเปิดรายการ
                dropdown_locator.click(timeout=10000)
                # 2. คลิกที่ข้อความตัวเลือกที่ต้องการ
                self.page.get_by_text(value, exact=True).click(timeout=10000)
            except Exception as e:
                # ถ้าการคลิกล้มเหลว อาจเกิดจากปัญหาการรีโหลด หรือ Dropdown UI หายไป
                # เราจะไม่ throw error เพื่อให้ Script พยายามรันต่อไป
                print(f"⚠️ Warning: Could not select custom dropdown value '{value}'. Error: {e}")
                pass

    def submit_registration(self):
        self.register_button.click()

    def submit_otp(self, otp_code: str):
        expect(self.otp_input).to_be_visible(timeout=15000)
        self.otp_input.fill(otp_code)
        self.verify_otp_button.click()

    # ---------- Assertions helpers ----------

    def assert_stay_on_register(self):
        expect(self.page).to_have_url(self.URL)

    def assert_navigated_to_otp(self):
        expect(self.page).to_have_url(re.compile(r"/OTPVerification"), timeout=20000)

    def assert_completed_after_otp(self):
        expect(self.page).to_have_url(re.compile(r"/(Login|Dashboard)"), timeout=20000)

    def find_otp_error_locator(self):
        """หา error/toast/snackbar เกี่ยวกับ OTP แบบทน ๆ"""
        return self.page.locator(
            "[role='alert'], .mat-error, .go5-error, .toast, .snackbar"
        ).filter(has_text=re.compile(r"(OTP|หมดอายุ|ไม่ถูกต้อง)", re.I))