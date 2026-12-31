# Create Contact

> **Module:** `ssi_partner`\
> **Model:** `res.partner`\
> **Menu:** Contacts > Contacts\
> **Actor:** user in group `Contacts`

## Pre-Condition

- **Data:** The master data records to be selected on the contact (**Religion**,
  **Ethnicity**, **Ownership Type**, **Entity Type**) exist. All of them are optional.
- **Access:** User is in group `Contacts`.

## Flow

1. Open the **Contacts > Contacts** menu.
2. Click the **Create** button.
3. Choose **Individual** or **Company** at the top of the form.
4. Fill in the required field:
   - **Name** _(required)_: Enter the name of the contact.
5. For an **Individual**, open the **Personal Information** page and fill in the
   identity fields as needed (all optional):
   - **Nickname**: Familiar or informal name the contact is commonly called by.
   - **Religion**: Selected from the **Religion** master data.
   - **Ethnicity**: Selected from the **Ethnicity** master data.
   - **Blood Type (ABO)**: One of `A`, `B`, `O`, `AB`.
   - **Blood Type (Rh)**: One of `+`, `-`.
   - **Marital Status**: One of Single, Married, Legal Cohabitant, Widower, Divorced.
     Defaults to Single.
   - **Spouse Complete Name**, **Spouse Birthdate**: Only visible when **Marital
     Status** is Married or Legal Cohabitant. Free text; they do not link to a contact
     record — use **Spouse** for that.
6. For an **Individual**, fill in the **Family** group on the same page as needed (all
   optional):
   - **Father**, **Mother**, **Guardian**, **Spouse**: Each a link to another individual
     contact. A contact cannot be set as its own father, mother, guardian, or spouse.
   - **Children**: Individual contacts linked as children of this contact. A contact
     cannot be added to its own children.
   - **Wards**: Read-only. Shows the contacts that have this contact set as their
     **Guardian**.
7. For a **Company**, open the **Company Information** page and select as needed (all
   optional):
   - **Ownership Type**: The company's ownership structure.
   - **Entity Type**: The company's legal entity type.
8. Click **Save**.

## Post-Condition

- A new contact is created and displayed in read mode.
- Saving fails with a validation error if **Father**, **Mother**, **Guardian**, or
  **Spouse** points to the contact itself, or if the contact is in its own **Children**.
- Setting **Father** or **Mother** adds this contact to that parent's **Children** list;
  changing or clearing it removes the contact from the previous parent's list. Setting
  **Guardian** does not affect **Children**; it is reflected on the guardian's **Wards**
  list.
- The **Open** button (before the **Contacts & Addresses** section) opens the Contacts
  list filtered to this contact's own addresses and sub-contacts, without writing any
  field.
