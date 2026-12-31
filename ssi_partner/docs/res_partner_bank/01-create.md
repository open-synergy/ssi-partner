# Create Bank Account

> **Module:** `ssi_partner`\
> **Model:** `res.partner.bank`\
> **Menu:** Contacts > Configuration > Bank Accounts > Bank Accounts\
> **Actor:** user in group `Banks Account`

## Pre-Condition

- **Data:** The contact that holds the account exists. The **Bank** and the **Bank
  Account Usage** records to be selected exist when they are used.
- **Access:** User is in group `Banks Account`.

## Flow

1. Open the **Contacts > Configuration > Bank Accounts > Bank Accounts** menu.
2. Click the **Create** button.
3. Fill in the required fields:
   - **Account Number** _(required)_: Enter the bank account number.
   - **Account Holder** _(required)_: Select the contact that owns the account.
4. Fill in the optional fields as needed:
   - **Bank**: Select the bank where the account is held.
   - **Usage**: Select the purpose of the account from the **Bank Account Usage** master
     data (e.g. Operational, Payroll).
5. Click **Save**.

## Post-Condition

- A new bank account is created and displayed in read mode.
- The account is listed in the **Bank Accounts** menu.
