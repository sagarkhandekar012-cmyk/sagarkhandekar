"""Generate a public resume based on the portfolio's verified profile; omit phone and street address."""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
from xml.sax.saxutils import escape

def create_resume(destination):
    doc = SimpleDocTemplate(destination, pagesize=A4, rightMargin=44, leftMargin=44, topMargin=42, bottomMargin=40,
        title="Sagar Khandekar - Software Tester", author="Sagar Rajaram Khandekar")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ResumeName", fontName="Helvetica-Bold", fontSize=23, leading=27, textColor=colors.HexColor("#20352f"), spaceAfter=5))
    styles.add(ParagraphStyle(name="ResumeRole", fontName="Helvetica-Bold", fontSize=11, leading=15, spaceAfter=6))
    styles.add(ParagraphStyle(name="ResumeBody", fontName="Helvetica", fontSize=9.6, leading=13.5, textColor=colors.HexColor("#303b40"), spaceAfter=4))
    styles.add(ParagraphStyle(name="ResumeSection", fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=colors.HexColor("#006c58"), spaceBefore=10, spaceAfter=5, keepWithNext=True))
    story = []
    def p(text, style="ResumeBody"):
        story.append(Paragraph(escape(text), styles[style]))
    def section(title, lines):
        p(title.upper(), "ResumeSection")
        for line in lines: p(line)
    p("Sagar Rajaram Khandekar", "ResumeName")
    p("Software Tester (QA) | Manual, API & Automation", "ResumeRole")
    p("Mumbai, Maharashtra, India | sagarkhandekar012@gmail.com")
    p("LinkedIn: linkedin.com/in/sagar-khandekar-623m")
    p("GitHub: github.com/sagarkhandekar012-cmyk")
    section("Profile", ["Software Tester with 1 year of experience at WDI Pvt. Ltd. (December 2025 - Present), testing web, Android and iOS applications. Logged and tracked 300+ defects. Hands-on REST API testing and browser automation with Playwright and Selenium."])
    section("Technical skills", ["Manual QA: Functional, regression, integration, smoke, sanity, negative and boundary testing; test design and defect reporting.",
        "API: Postman, REST, HTTP status codes, JSON, authentication, collections, environments, assertions and request chaining.",
        "Automation: Playwright (JavaScript/TypeScript), Selenium (Java), TestNG, Page Object Model, hooks, GitHub Actions.",
        "AI and performance: Playwright MCP, Copilot Agent Mode, k6, basic SQL/MySQL. Tools: Jira, Bugzilla, Figma, LambdaTest, Git/GitHub."])
    section("Professional experience", ["Software Tester | WDI Pvt. Ltd., Mumbai | December 2025 - Present",
        "- Logged and tracked 300+ defects with reproduction steps, expected/actual results, priority and evidence; retested fixes.",
        "- Tested business rules, booking states, access control and cross-role data consistency across web and mobile workflows.",
        "- Investigated REST API and backend errors; verified UI against Figma and supported sprint-based regression testing.",
        "- Automated selected login, table, dropdown and file-upload flows with Playwright and POM."])
    section("Selected project experience", ["Multi-role booking platform: Customer, Provider, Company Admin and Super Admin across seven service modules.",
        "Multi-portal learning platform: Admin, HR, Learner and Public portals; UI, integration and REST API testing.",
        "E-commerce and mobile applications: Cart, checkout, account management, compatibility and design validation."])
    section("Personal automation projects", ["Playwright MCP: AI-assisted test generation with verified browser interactions and POM; private project summary.",
        "Public GitHub: readyPlaywright-, K6_loadTesting, webwhatsapptest, seleniumjava-; browser automation, CI and load-testing practice."])
    section("Education and certifications", ["BCA | Punyashlok Ahilyadevi Holkar Solapur University | 2024",
        "IBM SQL and Relational Databases 101; Anudip Foundation QA Testing; TCS iON Career Edge - AI Foundation (2026)."])
    doc.build(story)
