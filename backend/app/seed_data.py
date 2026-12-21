"""Starter scheme knowledge base (pure data, no database imports).

Figures below were verified against the official sources listed in each record's `source_url`
(see notes per record). A real admin should still re-compare with the official source and click
"Mark verified" in the admin dashboard before relying on this for real use — that step is what
stamps `last_verified` in the database.
That is the "verified and versioned data" strategy from the project PPT.
"""

COMMON_ID_DOCS = ["Aadhaar card", "PAN card", "Passport-size photographs", "Bank account details / passbook"]

SCHEMES = [
    {
        "code": "STAND_UP_INDIA",
        "name": "Stand-Up India",
        "authority": "Department of Financial Services / SIDBI",
        "description": "Bank loans for first-time entrepreneurs from SC/ST communities and women to set up a new "
                       "(greenfield) manufacturing, services or trading enterprise (or activities allied to agriculture). "
                       "IMPORTANT: the scheme was framed to run up to 31.03.2025 in line with the 15th Finance Commission; "
                       "a successor scheme for 5 lakh first-time women/SC/ST entrepreneurs (term loans up to ₹2 crore) was "
                       "announced for FY 2025-26 but is not yet launched (per the official Department of Financial Services "
                       "page, last updated 05.02.2026). Verify with official sources before relying on this for real use.",
        "benefit_summary": "Composite bank loan of ₹10 lakh to ₹1 crore for a new enterprise.",
        "source_url": "https://www.standupmitra.in",
        "rules": [
            {"any": [
                {"field": "category", "op": "in", "value": ["SC", "ST"], "label": "SC/ST applicant"},
                {"field": "gender", "op": "eq", "value": "female", "label": "Woman applicant"},
            ], "label": "SC/ST applicant or woman applicant",
             "fail_msg": "Stand-Up India is for SC/ST applicants or women entrepreneurs."},
            {"field": "age", "op": "gte", "value": 18, "label": "Age 18 years or above",
             "fail_msg": "You must be at least 18 years old."},
            {"field": "stage", "op": "eq", "value": "new", "label": "Setting up a new (first-time) enterprise",
             "fail_msg": "This scheme is for new, first-time ventures, not existing businesses."},
            {"field": "sector", "op": "in", "value": ["manufacturing", "service", "trading", "agri_allied"],
             "label": "Manufacturing, service, trading or allied-to-agriculture business",
             "fail_msg": "Only manufacturing, service or trading businesses (and allied-to-agriculture activities) are covered."},
            {"field": "funding_need", "op": "between", "value": [1000000, 10000000],
             "label": "Loan size between ₹10 lakh and ₹1 crore",
             "fail_msg": "Loan size must be between ₹10 lakh and ₹1 crore."},
        ],
        "financial": {
            "loan_type": "Composite term loan + working capital", "min_amount": 1000000, "max_amount": 10000000,
            "subsidy_pct": 0, "interest_rate_pct": None,
            "interest_note": "Charged by the lending commercial bank (SCB) within the scheme's cap.",
            "repayment": "Up to 7 years, including a moratorium of up to 18 months.",
            "collateral_free": False,
            "collateral_note": "Credit-guarantee cover may be available through the national scheme of the lending bank.",
            "assistance": "Composite bank loan of ₹10 lakh to ₹1 crore; margin money (up to 15%, convergent with eligible "
                          "central/state schemes) — borrower must bring in at least 10% of the project cost as their own contribution.",
            "ease": 3, "indicative": True,
        },
        "documents": COMMON_ID_DOCS + ["Caste certificate (SC/ST applicants)", "Project report / business plan",
                                       "Proof of business address", "Educational / experience proof (if any)"],
        "how_to_apply": {
            "channel": "Online portal or any scheduled commercial bank branch",
            "portal_url": "https://www.standupmitra.in",
            "steps": ["Register on the Stand-Up Mitra portal.", "Prepare your project report.",
                      "Apply online or through a bank branch / the Lead District Manager.",
                      "Bank appraises the project and sanctions the loan."],
        },
    },
    {
        "code": "PMMY_MUDRA",
        "name": "Pradhan Mantri MUDRA Yojana (PMMY)",
        "authority": "MUDRA / Ministry of Finance",
        "description": "Collateral-free loans for non-farm micro and small businesses in manufacturing, trading "
                       "and services, in Shishu, Kishor, Tarun and Tarun Plus categories.",
        "benefit_summary": "Collateral-free business loan up to ₹20 lakh (Tarun Plus is for prior Tarun borrowers who repaid successfully).",
        "source_url": "https://www.mudra.org.in",
        "rules": [
            {"field": "age", "op": "gte", "value": 18, "label": "Age 18 years or above",
             "fail_msg": "You must be at least 18 years old."},
            {"field": "sector", "op": "in",
             "value": ["manufacturing", "service", "trading", "artisan", "street_vending"],
             "label": "Non-farm income-generating business",
             "fail_msg": "MUDRA covers non-farm businesses; crop farming is not covered."},
            {"field": "funding_need", "op": "lte", "value": 2000000, "label": "Funding need up to ₹20 lakh",
             "fail_msg": "MUDRA loans go up to ₹20 lakh (Tarun Plus is for prior Tarun borrowers who repaid successfully)."},
        ],
        "financial": {
            "loan_type": "Term loan / working capital", "min_amount": 10000, "max_amount": 2000000,
            "subsidy_pct": 0, "interest_rate_pct": None,
            "interest_note": "Set by the lending bank / NBFC / MFI. Compare offers before choosing.",
            "repayment": "Typically 3 to 5 years depending on the lender and loan type.",
            "collateral_free": True, "collateral_note": "No collateral required.",
            "assistance": "Shishu up to ₹50,000 / Kishor above ₹50,000 to ₹5 lakh / Tarun above ₹5 lakh to ₹10 lakh / "
                          "Tarun Plus above ₹10 lakh to ₹20 lakh (only for entrepreneurs who availed and successfully repaid "
                          "a prior Tarun loan, w.e.f 24.10.2024).",
            "ease": 4, "indicative": True,
        },
        "documents": COMMON_ID_DOCS + ["Proof of business / address", "Quotations for machinery or stock (if any)",
                                       "Caste certificate (if claiming a category benefit)"],
        "how_to_apply": {
            "channel": "Banks, NBFCs and MFIs; also the Udyamimitra portal",
            "portal_url": "https://www.udyamimitra.in",
            "steps": ["Decide the loan category by the amount you need.",
                      "Apply at a bank / NBFC / MFI or on Udyamimitra.",
                      "Submit KYC and business details.", "Lender sanctions and disburses the loan."],
        },
    },
    {
        "code": "PMEGP",
        "name": "Prime Minister's Employment Generation Programme (PMEGP)",
        "authority": "Ministry of MSME / KVIC",
        "description": "Credit-linked subsidy to help set up NEW non-farm micro enterprises in manufacturing and "
                       "services and generate local employment. Special categories (SC/ST/women/minorities/ex-servicemen/"
                       "transgenders/aspirational districts/NER) get a higher margin-money subsidy, especially in rural areas.",
        "benefit_summary": "Margin-money subsidy of 15% to 35% of project cost on a bank loan (up to ₹50 lakh manufacturing / ₹20 lakh service).",
        "source_url": "https://www.kviconline.gov.in/pmegpeportal",
        "rules": [
            {"field": "age", "op": "gte", "value": 18, "label": "Age 18 years or above",
             "fail_msg": "You must be at least 18 years old."},
            {"field": "stage", "op": "eq", "value": "new", "label": "New project (not an existing unit)",
             "fail_msg": "PMEGP supports new projects only, not existing units."},
            {"field": "sector", "op": "in", "value": ["manufacturing", "service", "artisan"],
             "label": "Manufacturing or service enterprise",
             "fail_msg": "PMEGP supports manufacturing and service units; pure trading is not covered (limited "
                         "business/trading activities with a ₹20 lakh cap exist under special conditions)."},
            {"field": "funding_need", "op": "lte", "value": 5000000, "label": "Project cost within the scheme ceiling",
             "fail_msg": "Project cost is above the scheme ceiling (manufacturing ₹50 lakh, service ₹20 lakh)."},
        ],
        "financial": {
            "loan_type": "Bank loan with margin-money subsidy", "min_amount": 0, "max_amount": 5000000,
            "subsidy_pct": 35, "interest_rate_pct": None,
            "interest_note": "Bank loan interest as set by the bank.",
            "repayment": "Typically 3 to 7 years after an initial moratorium.",
            "collateral_free": False,
            "collateral_note": "Small projects may be collateral-free (CGTMSE covers eligible PMEGP loans; "
                              "AGF 0.55% p.a. above ₹10 lakh up to ₹50 lakh; 10% concession for eligible social categories).",
            "assistance": "Margin-money subsidy: general category 25% rural / 15% urban; special categories "
                          "(SC/ST/OBC/PH/Women/Ex-Servicemen/Transgenders/Aspirational districts/NER) 35% rural / 25% urban. "
                          "Own contribution: 10% of project cost (general) / 5% (special categories).",
            "ease": 3, "indicative": True,
        },
        "documents": COMMON_ID_DOCS + ["Caste / special-category certificate", "Project report",
                                       "Education certificate (for larger projects)", "Rural area certificate (if rural)",
                                       "EDP training certificate (after sanction)"],
        "how_to_apply": {
            "channel": "PMEGP e-portal, then bank, KVIC / KVIB / DIC",
            "portal_url": "https://www.kviconline.gov.in/pmegpeportal",
            "steps": ["Register and apply on the PMEGP e-portal.", "Upload ID, project report and certificates.",
                      "District task force interviews you and forwards to a bank.",
                      "Bank sanctions the loan; the subsidy is credited to the bank after you start the unit."],
        },
    },
    {
        "code": "NSFDC_TERM_LOAN",
        "name": "NSFDC Concessional Term Loan (Scheduled Castes)",
        "authority": "National Scheduled Castes Finance & Development Corporation (NSFDC)",
        "description": "Concessional loans for Scheduled Caste beneficiaries to start income-generating activities, "
                       "routed through State Channelising Agencies / PM-SURAJ portal.",
        "benefit_summary": "Concessional-rate term loan for income-generating activities of SC beneficiaries "
                           "(units costing >₹1.40 lakh and ≤₹50.00 lakh; loan up to ₹45.00 lakh).",
        "source_url": "https://www.nsfdc.nic.in",
        "rules": [
            {"field": "category", "op": "eq", "value": "SC", "label": "Belongs to a Scheduled Caste",
             "fail_msg": "NSFDC schemes are for Scheduled Caste beneficiaries."},
            {"field": "age", "op": "gte", "value": 18, "label": "Age 18 years or above",
             "fail_msg": "You must be at least 18 years old."},
            {"field": "family_income", "op": "lte", "value": 500000, "label": "Family income within the NSFDC limit (₹5.00 lakh)",
             "fail_msg": "Annual family income must not exceed ₹5.00 lakh (rural and urban; effective 7 Jan 2026)."},
        ],
        "financial": {
            "loan_type": "Concessional term loan", "min_amount": 0, "max_amount": 4500000,
            "subsidy_pct": 0, "interest_rate_pct": 8,
            "interest_note": "NSFDC charges 4% to the SCA/CA; the beneficiary pays 8% p.a.",
            "repayment": "Quarterly instalments within 7 years, including a 6-month moratorium (12 months for plantation and construction).",
            "collateral_free": False,
            "collateral_note": "Security requirements depend on the channelising agency and loan size.",
            "assistance": "NSFDC funds up to 90% of the project cost (above ₹1.25 lakh and up to ₹45.00 lakh per unit) "
                          "for units costing >₹1.40 lakh and ≤₹50.00 lakh.",
            "ease": 2, "indicative": True,
        },
        "documents": COMMON_ID_DOCS + ["Caste certificate", "Income certificate", "Project report",
                                       "Residence proof", "Quotations for assets"],
        "how_to_apply": {
            "channel": "State Channelising Agency (SCA) / NSFDC",
            "portal_url": "https://www.nsfdc.nic.in",
            "steps": ["Find your State Channelising Agency on the NSFDC website.",
                      "Submit the application with caste and income certificates.",
                      "Agency appraises and recommends the proposal to NSFDC.",
                      "Loan is sanctioned and released as per the scheme."],
        },
    },
    {
        "code": "NSTFDC_TERM_LOAN",
        "name": "NSTFDC Term Loan (Scheduled Tribes)",
        "authority": "National Scheduled Tribes Finance & Development Corporation (NSTFDC)",
        "description": "Concessional financial assistance for Scheduled Tribe beneficiaries to take up "
                       "income-generating activities through State Channelising Agencies.",
        "benefit_summary": "Concessional term loan for income-generating activities of ST beneficiaries "
                           "(units costing up to ₹50.00 lakh; loan up to 90% of unit cost).",
        "source_url": "https://nstfdc.tribal.gov.in",
        "rules": [
            {"field": "category", "op": "eq", "value": "ST", "label": "Belongs to a Scheduled Tribe",
             "fail_msg": "NSTFDC schemes are for Scheduled Tribe beneficiaries."},
            {"field": "age", "op": "gte", "value": 18, "label": "Age 18 years or above",
             "fail_msg": "You must be at least 18 years old."},
        ],
        "financial": {
            "loan_type": "Concessional term loan", "min_amount": 0, "max_amount": 4500000,
            "subsidy_pct": 0, "interest_rate_pct": 6,
            "interest_note": "Beneficiary pays 6% p.a. for loan ≤₹5.00 lakh, 8% p.a. up to ₹10.00 lakh, "
                            "10% p.a. above ₹10.00 lakh (SCA charges 3%/5%/7% of the loan amount, respectively).",
            "repayment": "Quarterly instalments within 5 years, including the moratorium period.",
            "collateral_free": False, "collateral_note": "Depends on the channelising agency and loan size.",
            "assistance": "Up to 90% of unit cost (≤₹50.00 lakh). Promoter contribution: not insisted on up to ₹1.00 lakh; "
                          "2% above ₹1.00–2.50 lakh; 3% above ₹2.50–5.00 lakh; 5% above ₹5.00 lakh.",
            "ease": 2, "indicative": True,
        },
        "documents": COMMON_ID_DOCS + ["Scheduled Tribe certificate", "Income certificate", "Project report",
                                       "Residence proof"],
        "how_to_apply": {
            "channel": "State Channelising Agency (SCA) / NSTFDC",
            "portal_url": "https://nstfdc.tribal.gov.in",
            "steps": ["Contact your State Channelising Agency for NSTFDC.", "Submit the application with certificates.",
                      "Proposal is appraised and recommended.", "Loan is sanctioned and released."],
        },
    },
    {
        "code": "NBCFDC_TERM_LOAN",
        "name": "NBCFDC Individual Loan Scheme (Backward Classes)",
        "authority": "National Backward Classes Finance & Development Corporation (NBCFDC)",
        "description": "Concessional loans for OBC beneficiaries below the prescribed income limit to start or "
                       "expand self-employment ventures, routed through State Channelising Agencies. The separate "
                       "'Small Loan for Individual' scheme (income ≤₹3.00 lakh, max ₹1,25,000) is a different scheme.",
        "benefit_summary": "Concessional term loan for OBC beneficiaries' self-employment ventures "
                           "(income ≤₹5.00 lakh; up to ₹25.00 lakh per beneficiary).",
        "source_url": "https://nbcfdc.gov.in",
        "rules": [
            {"field": "category", "op": "eq", "value": "OBC", "label": "Belongs to an OBC community",
             "fail_msg": "NBCFDC schemes are for OBC beneficiaries."},
            {"field": "age", "op": "gte", "value": 18, "label": "Age 18 years or above",
             "fail_msg": "You must be at least 18 years old."},
            {"field": "family_income", "op": "lte", "value": 500000, "label": "Family income within the NBCFDC limit (₹5.00 lakh)",
             "fail_msg": "Annual family income must not exceed ₹5.00 lakh."},
        ],
        "financial": {
            "loan_type": "Concessional term loan", "min_amount": 0, "max_amount": 2500000,
            "subsidy_pct": 0, "interest_rate_pct": 7,
            "interest_note": "Beneficiary pays 7% p.a. for loan ≤₹1.25 lakh and 8% p.a. above ₹1.25 lakh "
                            "(NBCFDC charges 4%/5% to the channel partner, respectively).",
            "repayment": "4 years for loans up to ₹1.25 lakh; 7 years above that.",
            "collateral_free": False, "collateral_note": "Depends on the channelising agency and loan size.",
            "assistance": "85% NBCFDC / 15% partner-beneficiary share; up to ₹25.00 lakh per beneficiary "
                          "for income-generating activities (income ≤₹5.00 lakh).",
            "ease": 2, "indicative": True,
        },
        "documents": COMMON_ID_DOCS + ["OBC certificate", "Income certificate", "Project report", "Residence proof"],
        "how_to_apply": {
            "channel": "State Channelising Agency (SCA) / NBCFDC",
            "portal_url": "https://nbcfdc.gov.in",
            "steps": ["Find your State Channelising Agency.", "Apply with caste and income certificates.",
                      "Proposal is appraised and recommended.", "Loan is sanctioned and released."],
        },
    },
    {
        "code": "PM_VISHWAKARMA",
        "name": "PM Vishwakarma",
        "authority": "Ministry of MSME",
        "description": "Support for traditional artisans and craftspeople: recognition, skill training, a toolkit "
                       "incentive and low-interest credit. Covers 18 family-based traditional trades "
                       "(unorganized, self-employment, one member of family); not for artisans who availed "
                       "PMEGP/PM SVANidhi/Mudra in the last 5 years.",
        "benefit_summary": "Recognition, training stipend (₹500/day), toolkit incentive (₹15,000) and collateral-free credit at 5%.",
        "source_url": "https://pmvishwakarma.gov.in",
        "rules": [
            {"field": "sector", "op": "eq", "value": "artisan",
             "label": "Works in a traditional artisan / craft trade",
             "fail_msg": "This scheme is only for listed traditional artisan trades."},
            {"field": "age", "op": "gte", "value": 18, "label": "Age 18 years or above",
             "fail_msg": "You must be at least 18 years old."},
            {"field": "funding_need", "op": "lte", "value": 300000, "label": "Funding need within the scheme's credit limit",
             "fail_msg": "Credit under this scheme is capped at ₹3 lakh (two tranches)."},
        ],
        "financial": {
            "loan_type": "Collateral-free enterprise development loan in tranches", "min_amount": 0,
            "max_amount": 300000, "subsidy_pct": 0, "interest_rate_pct": 5,
            "interest_note": "5% p.a. to the beneficiary; MoMSME pays an interest subvention (cap 8%); GoI bears credit-guarantee fees.",
            "repayment": "First tranche (₹1 lakh) repaid over 18 months; second tranche (₹2 lakh) over 30 months.",
            "collateral_free": True, "collateral_note": "No collateral required.",
            "assistance": "Recognition certificate and ID card; 5-7 day basic training (40h) + 15-day advanced training (120h); "
                          "stipend ₹500/day; toolkit incentive ₹15,000; digital incentive Re 1 per transaction (max 100/month); "
                          "credit ₹1 lakh + ₹2 lakh in two tranches.",
            "ease": 4, "indicative": True,
        },
        "documents": COMMON_ID_DOCS + ["Mobile number linked to Aadhaar", "Proof of trade / craft",
                                       "Bank account in your name"],
        "how_to_apply": {
            "channel": "PM Vishwakarma portal via Common Service Centres (CSC)",
            "portal_url": "https://pmvishwakarma.gov.in",
            "steps": ["Visit a Common Service Centre or the portal.", "Register with Aadhaar and mobile number.",
                      "Verification by the Gram Panchayat / Urban Local Body and district committee.",
                      "Complete training and receive the PM Vishwakarma certificate and ID card.",
                      "Apply for the toolkit incentive and credit."],
        },
    },
]
