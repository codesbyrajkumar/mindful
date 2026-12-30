from backend.config import get_settings
from backend.database import init_app_db
from backend.ingestion.pipeline import (
    DuplicateDocumentError,
    ingest_document,
)

DOCUMENTS = {
    "expense_policy.txt": """
Enterprise Expense Reimbursement Policy

Employees must submit receipts for all expenses exceeding INR 500.
Expenses above INR 25,000 require department head approval.
Travel reimbursements must be submitted within 30 days.
Personal purchases are not eligible for reimbursement.
Unapproved expenses must be reviewed by the Finance department.
""",
    "risk_policy.txt": """
Enterprise Risk Management Policy

High-risk customers require enhanced due diligence.
Critical risk events must be escalated within 24 hours.
The Risk department reviews unresolved incidents weekly.
Suspicious transactions require manual compliance review.
Risk assessments must be updated every six months.
""",
    "financial_report.txt": """
Synthetic Enterprise Financial Report 2025

Annual revenue reached INR 125 million.
Operating expenses totaled INR 87 million.
Operating profit reached INR 38 million.
Technology and Sales were the largest revenue contributors.
Management recommends reducing unnecessary operating expenses.
""",
    "information_security.txt": """
Enterprise Information Security Policy

All employees must enable multi-factor authentication.
Passwords must contain at least 12 characters.
Sensitive information must be encrypted at rest and in transit.
Security incidents must be reported within one hour.
Access permissions must be reviewed quarterly.
""",
    "procurement_policy.txt": """
Enterprise Procurement Policy

Purchases above INR 100,000 require competitive quotations.
At least three vendors must be evaluated for major purchases.
Vendor contracts require legal and finance approval.
Procurement records must be retained for seven years.
Conflicts of interest must be disclosed.
""",
    "customer_policy.txt": """
Enterprise Customer Management Policy

Customer records must be accurate and regularly updated.
High-risk customer onboarding requires compliance approval.
Customer complaints must receive a response within 48 hours.
Personal information must not be shared without authorization.
Customer satisfaction is reviewed quarterly.
""",
}


def main():
    settings = get_settings()
    settings.prepare_directories()
    init_app_db()

    for filename, content in DOCUMENTS.items():
        try:
            document = ingest_document(
                filename,
                content.strip().encode(),
            )

            print(f"{filename}: {document.chunk_count} chunks")

        except DuplicateDocumentError:
            print(f"{filename}: already exists")

    print("Sample document ingestion complete")


if __name__ == "__main__":
    main()
