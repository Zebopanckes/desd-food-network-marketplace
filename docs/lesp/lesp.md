# Legal

## UK GDPR & Data Protection Act 2018

- **Lawful basis (Article 6(1)(b)):** Processing customer order and delivery data is necessary for the performance of a contract (fulfilling food orders placed on the marketplace).
- **Data minimisation (Article 5(1)(c)):** Only the minimum required fields (`customerId`, `basketId`, `orderId`, delivery summary) are passed through Camunda process variables in Functionality 1 and 2.
- **Storage limitation (Article 5(1)(e)):** A retention policy is required to define how long completed and cancelled order records are kept before anonymisation or deletion.
- **Data subject rights (Articles 15 & 17):** Customers must be able to request access to their personal data or request erasure (right to be forgotten) from the platform.

## Financial Regulation & PCI-DSS

- External payment processor: card details are never stored or transported in plain text, as shown in Functionality 2; the Customer depends on the Marketplace for "secure payment" in the I* dependency model.

## Consumer Rights (Consumer Rights Act 2015, Consumer Contracts Regulations 2013)

- Transparent order review in Functionality 1 (`review and confirm order`):
  - If there is unavailable stock in the customer's order, they are notified before payment and are able to amend their basket (`stock shortage detected` process in F1).
- Customers are able to submit a food quality concern, as shown in the strategic BPMN.
- The Customer depends on the Producer for "safe, accurate local produce and fulfilment", as shown in the I* dependency model.

## UK Food Information Regulations 2014

- Allergen information: the Marketplace depends on the Producer for "accurate stock and allergen info" in the I* dependency model.

## Producer Settlement & Financial Auditability

- **Weekly settlement audit trail:** Functionality 2 (`Record pending settlements` and weekly settlement batching) records each producer's net share after the 5% commission and maintains an auditable history in Camunda Operate to support producer tax and accounting obligations, with manual follow-up escalation (`flag-settlement-manual-followup`) if a payout fails.

# Ethical and Social

- Reducing food miles.
- Giving customers a choice in Camunda forms regarding stock shortages or failed payments.
- Helping potentially vulnerable people by working with local support groups.
- Helping to grow the local economy by working with small local businesses.
- Growing the local economy via multi-vendor checkouts and connecting local producers to the marketplace (F1 `split into producer-specific order requirements`; "buy local products conveniently" in the I* rationale model).
- Supporting producers with limited technical skills: the Producer requires a "Simple listing and inventory tool" from the Marketplace in the I* rationale model.
- **Commission fairness:** 5% commission calculation and transparency to producers (F2 `Calculate 5% commission`), linked to the Producer fair-income vs low-admin tensions modelled in our I* SR model.
- Transparent disclosure of AI-assisted code.

# Professional

## BCS Code of Conduct & Software Engineering Standards

- **Usability & accessibility:** Camunda Forms were designed to be clear and accessible for users and producers with limited technical knowledge (`review-and-confirm-order`, `remove-or-replace-product`, `inform-and-amend-basket` in F1; `form-retry-or-cancel-payment` and `form-review-failed-settlement` in F2).
- **Reliability & fault tolerance:** Both processes implement structured error handling — 3-attempt retry limits, automatic stock reservation release (`release-stock-reservation`) on order/payment failure, and manual follow-up escalation for failed producer notifications or settlements.
- **Honest limitations & Task 2 roadmap:** Task 1 uses simulated local services and in-memory Python storage (`f1_worker.py` and `f2_worker.py`) for local Camunda 8 Run execution; in Task 2 these will be replaced with a persistent database and live external payment/inventory APIs.
- **Version control & AI transparency:** All models, forms, and worker code are maintained in GitHub with an auditable commit history, alongside transparent disclosure of AI-assisted code development in line with UWE Bristol academic conduct policy.

# References

- BCS, The Chartered Institute for IT (2022) *Code of Conduct for BCS Members*. Available at: https://www.bcs.org/membership-and-registrations/become-a-member/bcs-code-of-conduct/ (Accessed: 4 December 2026).
- *Consumer Contracts (Information, Cancellation and Additional Charges) Regulations 2013*, SI 2013/3134. Available at: https://www.legislation.gov.uk/uksi/2013/3134/contents (Accessed: 4 December 2026).
- *Consumer Rights Act 2015* (c. 15). Available at: https://www.legislation.gov.uk/ukpga/2015/15/contents (Accessed: 4 December 2026).
- *Data Protection Act 2018* (c. 12). Available at: https://www.legislation.gov.uk/ukpga/2018/12/contents (Accessed: 4 December 2026).
- *Food Information Regulations 2014*, SI 2014/1855. Available at: https://www.legislation.gov.uk/uksi/2014/1855/contents (Accessed: 4 December 2026).
- *Food Information (Amendment) (England) Regulations 2019*, SI 2019/1218. Available at: https://www.legislation.gov.uk/uksi/2019/1218/contents (Accessed: 4 December 2026).
- PCI Security Standards Council (2022) *Payment Card Industry (PCI) Data Security Standard: Requirements and Testing Procedures, Version 4.0*. Available at: https://www.pcisecuritystandards.org/document_library/ (Accessed: 4 December 2026).
- *UK General Data Protection Regulation* (2018) (Retained EU Regulation 2016/679). Available at: https://www.legislation.gov.uk/eur/2016/679/contents (Accessed: 4 December 2026).

- **TODO:** Read the laws a bit and write better points.
- **TODO:** Reference the regulations.

## For the Slides

- Keep them clean and scannable: 1 slide each for Legal, Ethical & Social, Professional, and References.
- Use a 3-column table (`issue | I*/BPMN link | implementation decision`) with fuller details in speaker notes or on an adjacent slide.
