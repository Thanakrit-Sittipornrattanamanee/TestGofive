import re
import time
import pytest
from playwright.sync_api import Page, expect
from pages.registration_page import RegistrationPage

# -------- Test Data (ตามโจทย์) --------
FIXED_DATA = {

    "phone": "0967690708",
    "otp": "123456",
    "promo_code": "FREE15DAY",
    "business_type": "บริษัทจำกัด", 
    "user_count": "1 - 50",
}

def generate_unique_email() -> str:
    """สร้างอีเมลไม่ซ้ำ"""
    ts = int(time.time() * 1000)
    return f"autotest{ts}@gmail.com"


# -------- Fixtures --------
@pytest.fixture
def reg_page(page: Page):
    rp = RegistrationPage(page)
    rp.goto()
    return rp


# -------- Test Cases --------

def test_tc001_002_successful_registration_and_otp_flow(reg_page: RegistrationPage, page: Page):
    """
    TC-001: ลงทะเบียนสำเร็จด้วย Promo Code
    TC-002: ตรวจสอบ OTP สำเร็จ
    """
    test_email = generate_unique_email()

    reg_page.fill_registration_form(
        company="Automation.",
        email=test_email,
        first_name="Test",
        last_name="Automate",
        phone=FIXED_DATA["phone"], 
        promo_code=FIXED_DATA["promo_code"],
        business_type_value=FIXED_DATA["business_type"], 
        user_count_value=FIXED_DATA["user_count"],
        accept_terms=True,
    )
    reg_page.submit_registration()

    # ไปหน้า OTP
    reg_page.assert_navigated_to_otp()

    # กรอก OTP ถูกต้อง
    reg_page.submit_otp(FIXED_DATA["otp"]) 

    # สำเร็จ (ไปหน้า Login/Dashboard)
    reg_page.assert_completed_after_otp()
    print(f"\n✅ SUCCESS: registered {test_email} with promo & verified OTP")


def test_tc003_required_field_validation(reg_page: RegistrationPage, page: Page):
    """
    TC-003: Validation เมื่อเว้นบังคับกรอก
    """
    reg_page.submit_registration()
    reg_page._touch_all_required_fields()
    reg_page.assert_stay_on_register()

    # ตรวจสอบ Class Error: go5-error (ตามที่ Debug พบ)
    expect(reg_page.first_name_input).to_have_class(re.compile(r"\bgo5-error\b"))
    expect(reg_page.email_input).to_have_class(re.compile(r"\bgo5-error\b"))
    expect(reg_page.phone_input).to_have_class(re.compile(r"\bgo5-error\b"))


def test_tc004_invalid_phone_number(reg_page: RegistrationPage, page: Page):
    """
    TC-004: เบอร์โทรไม่ถูกต้อง (เช่นสั้นเกิน/ตัวอักษร)
    """
    reg_page.fill_registration_form(
        company="Automation Co.",
        email=generate_unique_email(),
        first_name="Test",
        last_name="InvalidPhone",
        phone="123",  # invalid
        business_type_value=FIXED_DATA["business_type"],
        user_count_value=FIXED_DATA["user_count"],
        accept_terms=True,
    )
    reg_page.submit_registration()
    reg_page._touch_all_required_fields()

    # คาดหวัง error state ที่ช่องเบอร์ (เช็ค class)
    expect(reg_page.phone_input).to_have_class(re.compile(r"\bgo5-error\b"), timeout=10000)


def test_tc005_expired_or_invalid_otp_edge_case(reg_page: RegistrationPage, page: Page):
    """
    TC-005: OTP ไม่ถูกต้อง/หมดอายุ
    """
    test_email = generate_unique_email()
    
    # ส่งข้อมูลครบเพื่อไปหน้า OTP (ใช้ Keyword Arguments เพื่อความชัดเจนและป้องกัน Error)
    reg_page.fill_registration_form(
        company="OTP Invalid Test",
        email=test_email,
        first_name="Test",
        last_name="OTP",
        phone=FIXED_DATA["phone"], 
        business_type_value=FIXED_DATA["business_type"],
        user_count_value=FIXED_DATA["user_count"],
        accept_terms=True,
    )
    reg_page.submit_registration()

    reg_page.assert_navigated_to_otp()

    # กรอก OTP ผิด
    reg_page.submit_otp("000000")

    # หา error เกี่ยวกับ OTP
    error_locator = reg_page.find_otp_error_locator()
    expect(error_locator).to_be_visible(timeout=10000)