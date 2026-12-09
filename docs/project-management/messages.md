# Project management evidence

- Jira: https://desd-group24.atlassian.net/jira/software/projects/SCRUM
- Product backlog and sprint plans are recorded here and in Jira.

## Communication record keeping

#### 11/10/2026 Alec sent this message on WhatsApp:

Shared the Jira workspace (`https://desd-group24.atlassian.net`) and sent GitHub repository invite links to all group members' university email addresses to complete Sprint 0 setup.

#### 19/10/2026 Alec sent this message on WhatsApp:

We have another stand-up this session. I've simplified the Jira tickets and condensed them down — the description contains all the details, and at the end just commit what you have in a markdown doc with the task key (`SCRUM-X`) in the commit message. Send a message if you're unsure on anything.

Use case selection: I think Use Case 2 (customer multi-vendor order checkout and payment) is best for fulfilling the spec — it splits into two solid processes (checkout/order then payment/settlement) and covers exception handling and external services that the brief wants.

#### 21/10/2026 Alec sent this message on WhatsApp:

Just a reminder whenever you open the repo or are about to push something: pull first to sync any changes and add the task key (like `SCRUM-11`) to the commit message.

#### 23/10/2026 Alec sent this message on WhatsApp:

Oke doke, reviewed where we're at. This is what's left for Sprint 1:

Ash and Okan: finish your BPMN parts and commit them. Once they're in I'll merge everything into one diagram and we'll do a group review and record it.

Bartek: your part needs a small tweak. At the moment every customer goes through "respond to quality incident". If you can make these changes:

* Customers should end at "Receive confirmation, delivery or collection". Producers should end at "Receive weekly settlement".
* Add separate short paths for the quality incident steps. Customers: "Quality concern noticed → Report food quality concern → end", plus a message start "Safety notice received → Act on safety notice → end". Producers: message start "Incident response requested → Respond to quality incident → end".
* Tell me if it doesn't make sense I can put more detail in your folder readme.

Stakeholder analysis: I'll do this with Bartek. Only the processes table, the payment and certification entries and the assumptions matter for Sprint 1.

Okan: you don't need to wait for the analysis. Scope the two functionalities, checkout and order processing, payment processing and settlement now, and Ash can help.

#### 28/10/2026 Alec sent this message on WhatsApp:

Coordinated the Sprint 1 review recording session with a shared presentation and script, and confirmed submission of the Sprint 1 package (zipped video, GitHub link, and Jira screenshots) to Blackboard.

#### 09/11/2026 Alec sent this message on WhatsApp:

Checkpoint tomorrow. Where we are / what to work on now (Sprint 2 deadline 19th Nov):

Bartek

- SCRUM-26 (SD model, due Wed 11): finish and push to `i-star/`
- Then SCRUM-31 (Camunda user tasks and forms, due 17th). Start looking at it once the SD is done

Okan

- SCRUM-29 (SR model, due Wed 11): review Alec's semi-finished version
- SCRUM-28 (Operational BPMN: Payment & Settlement, due Fri 13): start now

Ashley

- SCRUM-27 (Operational BPMN: Checkout & Order Processing, due Fri 13): keep going
- Then SCRUM-34 (service tasks, variables, gateways, due 17th)

Alec

- SCRUM-30 traceability: first two columns done, ops BPMN + Camunda columns to fill once your BPMNs are in
- SCRUM-32 (initial Camunda processes) and SCRUM-33 (evidence/review readiness) after that

By tomorrow, please:

- Push whatever you have, even if it's rough (with the `SCRUM-X` key in the commit)
- Be ready to say in 1–2 lines: where you're at, what's blocking you, what's next

To agree tomorrow: producer notification timing. I suggest after payment succeeds, which is what Use Case 2 says. Okan and Ashley, this affects your BPMNs.

#### 13/11/2026 Alec sent this message on WhatsApp:

I'm going to start the operational BPMN for Functionality 1. If you've done anything for it yet Ash, push it, otherwise I'll finish it today.

Bartek, can you push the updated i* dependency model without the areas around the actors and tidy up the layout.

Okan, I'll review the BPMN you're doing, push anything if you've done more.

Please get this done ASAP as we still have the Sprint 2 video to record and submit.

#### 18/11/2026 Alec sent this message on WhatsApp:

Coordinated the Sprint 2 review call, shared the run order document (`Sprint2_Video_Run_Order.docx`), and completed the Sprint 2 submission ahead of the 19th November deadline.

#### 26/11/2026 Alec sent this message on WhatsApp:

I've linked the Camunda project with the `camunda/` folder in the repository. On Camunda Web Modeler there is a sync with GitHub option now — we can work directly from Camunda and sync updates straight to the `camunda/` folder in the repo.

#### 30/11/2026 Alec sent this message on WhatsApp:

Tested both F1 and F2 workers and merged them into a `start.bat` launcher that starts the F1 and F2 workers in PowerShell windows and gives options 1–9 for different demo scenarios.

Remaining items for Task 1 (deadline 10th December):

- Bartek: LESP evaluation slides (`SCRUM-40`)
- Ashley: review the traceability matrix against all diagrams to make sure everything lines up
- Group: complete and sign off the Contribution Matrix

#### 07/12/2026 Alec sent this message on WhatsApp:

All that's left is the LESP slides (Bartek) and the Contribution Matrix which we'll review and get signed off by everyone tomorrow. Also pushing fixes to the traceability matrix (file paths, Python workers in the Camunda artefacts table, and updated Sprint 3 worker status). The live Task 1 presentation will be in late January.

#### 08/12/2026 Alec sent this message on WhatsApp:

Shared `Contributions-Matrix-Task1.docx` drafted from Git commit history for the group to review and flag any disagreements or adjustments before signing, and followed up with Bartek to push the finished LESP presentation slides to `docs/lesp/`.
