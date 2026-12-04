# Legal
## GDPR
 - Lawful basis - Customers order food from the platform therefore it's legal for us to collect necessary data
 - data minimisation -  only collecting and using minimum ammount of required information to fulfill the order, things like customerID and orderID in functionality 1 
 - storage limitation - need a policy on how long data from completed/cancelled orders is stored 
 - subject rights  - customers would be able to request either a deletion of their data or access to it from the platform 
## Financial regulation & PCI-DSS
 - external payment processor, details are never stored or transported in plain text as shown in Functionality 2, Customer depends on Marketplace for 'secure payment' in I* dependency
## Consumer rights (Consumer Rights Act 2015, Consumer Contracts Regulation)
 - Transpartent order review, function 1 'review and confirm order' 
    - if there's unavailable stock in the customers order they get notified before payment and are able to amends their basket - 'stock shortage detected' process in F1
 - customers are able to submit a food quality concern as shown in the strategic BPMN
 - Customer depends on Producer for "safe, accurate local produce and fullfilment" shown in I* Dependency 
## UK Food Information Regulation 2014
 - allergen information - Marketplace depends on Producer for "accurate stock and allergen info" in I* dependency 
 -

 # ethical and social 
 - reducing food miles
 - giving customers a choice in camunda forms in terms of stock shortages or failed payments 
 - helping potentially volnuerable people via working with local support groups
 - helping to grow the local economy via working with small local businesses
 - growing the local economy via multi-vendor checkouts and connecting local producers to the marketplace - F1 'split into producer-specific order requirements', "buy local products conveniently" in I* rationale
 - Supporting producers with limited technical skills - Producer required a "Simple listing and inventory tool" from the Marketplace in I* rationale 
 - Commission Fairness: 5% commission calculation and transparency to producers (F2 Calculate 5% commission), linked to the Producer fair-income vs low-admin tensions modelled in our i* SR model.
# Professional 
## BCS code of conduct
 - made the forms easy to use for users with limited technical knowledge - "reviev-and-confirm-order", "remove-or-replace-product" and "inform-and-amend-basket" forms 
 - github version centrol 
 - transparent disclosure of AI-assisted code
    -
    -




**read the laws a bit, write better points
** ref the regulations 