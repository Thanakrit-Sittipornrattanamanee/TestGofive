🤖 EMP-AO Registration System Automation Test

Project: Automation Tester Exam 1.0
Focus: Full Automation Test for EMP-AO Registration Flow
Author: (ใส่ชื่อผู้พัฒนา/ผู้สอบถ้ามี)

🧭 Project Overview

โครงการนี้ถูกพัฒนาขึ้นเพื่อทดสอบความถูกต้องและเสถียรภาพของระบบลงทะเบียนของ empeoI โดยครอบคลุมกรณีทดสอบหลักทั้งหมด ตั้งแต่การลงทะเบียนจนถึงการยืนยัน OTP และการตรวจสอบ Promo Code

🎯 Objective

Full Regression Test Coverage

✅ Successful Registration

✅ OTP Flow

✅ Promo Code Verification

✅ Edge Cases

✅ Input Validation

⚙️ Technology Stack
| Component          | Description             |
| ------------------ | ----------------------- |
| **Language**       | Python                  |
| **Framework**      | Playwright (Sync API)   |
| **Test Runner**    | Pytest                  |
| **Design Pattern** | Page Object Model (POM) |

โครงสร้างของโค้ดแบ่งออกเป็น 2 ส่วนหลัก:

tests/ → Test Logic (ชุด Test Cases)

pages/ → Element Locators & Actions

🧩 Code Robustness Highlights

ใช้ UUID Logic สำหรับการสร้าง Email แบบ Unique

ใช้ Custom Click Actions เพื่อจัดการ Dropdown ที่ไม่เป็นมาตรฐาน

มีการใช้ Fallback Logic (_resolve_company_input) เพื่อจัดการ Locator ที่ไม่เสถียร

🚀 Execution Instructions

ให้รันคำสั่งทั้งหมดจาก Root Directory ของโปรเจกต์ (C:\src\TestGofive>)

1️⃣ Activate Virtual Environment
.\venv\Scripts\Activate

2️⃣ Run Tests (Headed Mode)
pytest tests/ --headed --browser=firefox

💡 Note:
การรัน TC-001 / TC-002 จะสาธิตการ Auto-Fill ข้อมูลและนำทางถึงหน้า Login/Dashboard ได้จริง
แต่ Assertion จะล้มเหลว เนื่องจากปัญหาสภาพแวดล้อม (Environment) ซึ่งอธิบายในส่วนต่อไป

📊 Test Execution Analysis

ผลลัพธ์การรันแสดงสถานะ 100% FAILED
เนื่องจากพบ Critical Bugs ใน UAT Environment ที่ขัดขวางการตรวจสอบผลลัพธ์ (Assertion)

🛑 Root Cause Analysis
#	Bug Category	Impacted Test Cases	Root Cause & Evidence
1	Critical Frontend Blocker	TC-001, TC-004, TC-005	พบ Uncaught SyntaxError ใน JavaScript ของเว็บไซต์ ทำให้เกิด Reload Loop และ Unstable Rendering ซึ่งบล็อกการทำงานของ Script ใน Field แรก 'ชื่อผู้ประกอบการ'
2	Validation Display Bug	TC-003, TC-004	เว็บไซต์มีบั๊กในการตรวจสอบ Input Validation โดย ไม่แสดง Class Error (go5-error) บน Input Fields แม้ว่าข้อมูลจะว่างเปล่าหรือผิดรูปแบบ ส่งผลให้ Assertion ของ Script ล้มเหลว
✅ Conclusion: Code Readiness

โค้ด Automation ที่จัดทำขึ้นนี้มีความ ถูกต้อง ครบถ้วน และพร้อมใช้งาน เมื่อเว็บไซต์แก้ไขบั๊กที่ระบุแล้ว โดยโค้ดสามารถจัดการกรณีต่อไปนี้ได้สำเร็จ:

✅ Locator ที่ไม่เสถียร (ผ่าน Fallback Logic)

✅ Custom Dropdown และ Input ที่ซับซ้อน

✅ การสร้างข้อมูลแบบ Unique

✅ โครงสร้าง POM ที่อ่านง่ายและขยายต่อได้

🧠 Test Suite นี้พร้อมใช้งานทันที เมื่อระบบ UAT ของเว็บไซต์พร้อมสมบูรณ์

## 🎥 Demonstration Video

ตัวอย่างการรัน Test Case (TC-001 ถึง TC-005) สามารถดูได้จากลิงก์ด้านล่าง:

▶️ [EMP-AO Registration Automation Demo (Google Drive)](https://drive.google.com/file/d/1XDqFdnAawlFPaEiaGhVuEdvMzmVmAFsw/view?usp=sharing)

> วิดีโอแสดงการสาธิตการใช้งาน
