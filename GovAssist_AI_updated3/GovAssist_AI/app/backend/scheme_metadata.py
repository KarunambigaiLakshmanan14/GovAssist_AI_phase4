"""Verified official scheme descriptions, objectives, and application procedures sourced from official portals."""

VERIFIED_SCHEME_METADATA: dict[int, dict[str, str]] = {
    1: {
        "description": "Central Government income support scheme implemented by the Ministry of Agriculture & Farmers Welfare for landholding farmer families across India.",
        "objectives": "Supplement the financial needs of landholding farmers in procuring agricultural inputs to ensure proper crop health and steady yields.",
        "application_process": "Register online on https://pmkisan.gov.in/, complete Aadhaar-based e-KYC, or apply through a nearby Common Service Centre (CSC) / State Nodal Officer with land and bank details.",
    },
    2: {
        "description": "Tamil Nadu State higher education assurance scheme (Moovalur Ramamirtham Ammaiyar Higher Education Assurance Scheme) implemented by the Department of Social Welfare & Women Empowerment.",
        "objectives": "Enhance higher education enrollment among girl students who studied Classes 6 to 12 in Tamil Nadu government or government-aided schools by providing ₹1,000 per month.",
        "application_process": "Verify academic and bank details through your college or higher education institution nodal officer via the Tamil Nadu Social Welfare portal (https://tnsocialwelfare.tn.gov.in/en/pudhumai-penn-scheme).",
    },
    3: {
        "description": "Tamil Nadu State basic income entitlement scheme providing ₹1,000 per month via Direct Benefit Transfer (DBT) to eligible women heads of households.",
        "objectives": "Recognize women's unpaid household work and strengthen financial security and livelihood independence for women-headed families in Tamil Nadu.",
        "application_process": "Applications and grievance appeals are processed through designated Tamil Nadu State camps, e-Sevai centres, and district administration channels (https://www.tn.gov.in/).",
    },
    4: {
        "description": "Flagship skill-development and career-guidance initiative of the Government of Tamil Nadu offering industry-relevant technical training, language skills, and competitive exam coaching.",
        "objectives": "Bridge the industry-academia skill gap and improve employability of students and youth across Tamil Nadu through free, industry-certified training programs.",
        "application_process": "Register through your school/college nodal officer or directly on the official Naan Mudhalvan portal (http://naanmudhalvan.tn.gov.in/) to enroll in eligible skill courses.",
    },
    5: {
        "description": "Central Government flagship health assurance scheme managed by the National Health Authority (NHA), offering cashless secondary and tertiary hospital care up to ₹5 lakh per family per year.",
        "objectives": "Protect vulnerable and low-income families against catastrophic medical expenses at empanelled public and private hospitals across India.",
        "application_process": "Check eligibility and download your Ayushman Card on https://beneficiary.nha.gov.in/ using Aadhaar e-KYC, or visit an empanelled hospital / CSC.",
    },
    6: {
        "description": "Central Government Housing for All mission providing financial assistance and subsidies to eligible families for constructing or acquiring a permanent (pucca) house.",
        "objectives": "Address housing shortages across India by enabling eligible households to own a safe, permanent home with basic civic amenities.",
        "application_process": "Apply online through the PMAY portal (https://pmaymis.gov.in/) or via local Urban Local Bodies / Common Service Centres with Aadhaar, income, and property documents.",
    },
    7: {
        "description": "Tamil Nadu State social security pension scheme providing ₹1,200 monthly financial support to eligible destitute senior citizens aged 60 and above.",
        "objectives": "Provide steady monthly financial assistance and social security to elderly citizens in Tamil Nadu who lack adequate means of support.",
        "application_process": "Apply online through the Tamil Nadu e-Sevai portal (https://eservices.tn.gov.in/) or submit an application at the local Taluk Office / Revenue Divisional Office.",
    },
    8: {
        "description": "Tamil Nadu State health insurance scheme providing cashless medical and surgical coverage up to ₹5 lakh per family per year at empanelled hospitals.",
        "objectives": "Ensure affordable, cashless secondary and tertiary healthcare access for eligible low-income families in Tamil Nadu.",
        "application_process": "Obtain an income certificate from the Village Administrative Officer/Tahsildar and enroll at the District Collectorate or CMCHIS kiosk (https://www.cmchistn.com/) with your Smart Ration Card.",
    },
    9: {
        "description": "Central Government maternity benefit scheme implemented by the Ministry of Women and Child Development offering cash support to pregnant women and lactating mothers.",
        "objectives": "Provide partial wage compensation and promote improved maternal and child nutrition and health practices.",
        "application_process": "Register through your local Anganwadi Centre / ASHA worker or apply online via the official PMMVY portal (https://pmmvy.wcd.gov.in/).",
    },
    10: {
        "description": "Central Government unified digital scholarship platform hosting central and state scholarship schemes for school and college students.",
        "objectives": "Simplify scholarship discovery, institution verification, and transparent Direct Benefit Transfer (DBT) disbursement to eligible students.",
        "application_process": "Complete One-Time Registration (OTR) and apply online at https://scholarships.gov.in/ with marksheets, income certificate, and institution bonafide verification.",
    },
    11: {
        "description": "Tamil Nadu State higher education assistance scheme providing ₹1,000 per month to eligible male students who studied Classes 6 to 12 in Tamil Nadu government schools.",
        "objectives": "Promote higher education enrollment and reduce financial barriers for male students pursuing degree, diploma, or ITI programs.",
        "application_process": "Submit and verify student details through your college nodal officer on the official UMIS portal (https://umis.tn.gov.in/).",
    },
    12: {
        "description": "Tamil Nadu State maternity benefit scheme providing ₹18,000 in financial and nutritional support to pregnant women through phased installments.",
        "objectives": "Improve maternal nutrition, encourage institutional deliveries, and reduce maternal and infant mortality in Tamil Nadu.",
        "application_process": "Register your pregnancy with the Village Health Nurse / Primary Health Centre to obtain a PICME ID and track benefits via https://picme3.tn.gov.in/.",
    },
    13: {
        "description": "Tamil Nadu State child welfare scheme providing ₹2,000 monthly financial assistance to orphaned children or children who have lost one parent until age 18.",
        "objectives": "Support continued schooling, care, and financial stability for vulnerable children in Tamil Nadu.",
        "application_process": "Apply through the District Child Protection Unit or Social Welfare Department (https://tnsocialwelfare.tn.gov.in/en/schemes) with age proof and guardian verification.",
    },
    14: {
        "description": "Tamil Nadu State entrepreneurship scheme providing up to 25% capital subsidy to first-generation entrepreneurs setting up manufacturing or service enterprises.",
        "objectives": "Encourage educated youth in Tamil Nadu to establish sustainable MSME ventures with subsidized term-loan support.",
        "application_process": "Submit your online application and project report through the Tamil Nadu MSME portal (https://www.msmeonline.tn.gov.in/).",
    },
    15: {
        "description": "Tamil Nadu State self-employment scheme offering up to 25% project-cost subsidy for unemployed youth to start micro manufacturing, service, or business enterprises.",
        "objectives": "Generate self-employment opportunities for educated unemployed youth across Tamil Nadu.",
        "application_process": "Apply online through the Tamil Nadu MSME portal (https://www.msmeonline.tn.gov.in/) with educational, income, and project profile documents.",
    },
    18: {
        "description": "Tamil Nadu State public transport welfare scheme offering free bus travel for women passengers in ordinary government town buses.",
        "objectives": "Increase women's safe daily mobility and participation in education, employment, and social activities.",
        "application_process": "No prior online application is required; eligible women passengers receive zero-fare tickets directly on ordinary government town buses (https://tnsocialwelfare.tn.gov.in/en/specilisationswomen-welfare/free-travel-for-women-in-government-buses).",
    },
    19: {
        "description": "Central Government rooftop solar subsidy scheme implemented by the Ministry of New and Renewable Energy providing up to ₹78,000 subsidy for residential solar installations.",
        "objectives": "Enable households to generate clean solar electricity and reduce monthly electricity bills.",
        "application_process": "Register with your electricity consumer number on the National Portal for Rooftop Solar (https://pmsuryaghar.gov.in/), select an empanelled vendor, and claim subsidy after inspection.",
    },
    20: {
        "description": "Central Government support scheme for traditional artisans and craftspeople offering recognition, skill training, ₹15,000 toolkit incentive, and collateral-free enterprise credit.",
        "objectives": "Strengthen traditional trade skills and improve access to modern tools, credit, and markets for artisans.",
        "application_process": "Register via a Common Service Centre (CSC) with Aadhaar biometric verification on the PM Vishwakarma portal (https://pmvishwakarma.gov.in/).",
    },
    21: {
        "description": "Central Government micro-credit facility under MoHUA providing collateral-free working capital loans up to ₹50,000 for urban street vendors.",
        "objectives": "Help street vendors resume and grow their livelihoods with affordable formal working capital and digital payment incentives.",
        "application_process": "Apply online on https://pmsvanidhi.mohua.gov.in/ or through a CSC / lending bank with your Vending Certificate or Letter of Recommendation.",
    },
    22: {
        "description": "Central Government micro-enterprise financing scheme providing collateral-free institutional loans up to ₹20 lakh for non-corporate, non-farm small and micro businesses.",
        "objectives": "Provide accessible formal credit to micro-enterprises and small business owners across manufacturing, trading, and services.",
        "application_process": "Apply through participating public/private sector banks, NBFCs, or the JanSamarth / Mudra portal (https://financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy).",
    },
    23: {
        "description": "Central Government voluntary contribution-based pension scheme administered by PFRDA guaranteeing a monthly pension of ₹1,000 to ₹5,000 from age 60.",
        "objectives": "Build long-term old-age income security for citizens, especially workers in the unorganised sector.",
        "application_process": "Enroll through your savings bank or post office branch or online banking portal (https://jansuraksha.gov.in/) with Aadhaar and mobile number.",
    },
    27: {
        "description": "Central Government voluntary and contributory pension scheme providing an assured ₹3,000 monthly pension after age 60 for unorganised sector workers.",
        "objectives": "Ensure old-age social protection for daily wage and unorganised workers earning ₹15,000 per month or less.",
        "application_process": "Register through a nearby Common Service Centre (CSC) or directly on the Maandhan portal (https://maandhan.in/) with Aadhaar and savings bank details.",
    },
    28: {
        "description": "Central Government contributory pension scheme offering ₹3,000 monthly pension after age 60 to eligible small and marginal farmers.",
        "objectives": "Provide assured old-age income security to small and marginal farmers after their active working years.",
        "application_process": "Enroll via a Common Service Centre (CSC) or on the official Maandhan portal (https://maandhan.in/) with Aadhaar, land records, and bank passbook.",
    },
    29: {
        "description": "Central Government crop insurance scheme offering financial protection to farmers against crop loss caused by natural calamities, pests, and diseases.",
        "objectives": "Stabilize farm income and shield farmers from agricultural losses from pre-sowing to post-harvest stages.",
        "application_process": "Apply online at https://pmfby.gov.in/, through your bank branch (for loanee farmers), or via a CSC before the seasonal cut-off date.",
    },
    30: {
        "description": "Central Government higher education financing scheme providing collateral-free, guarantor-free education loans and interest subvention support for meritorious students.",
        "objectives": "Ensure no meritorious student is denied quality higher education due to financial constraints.",
        "application_process": "Register and submit a unified education loan application to participating banks on https://pmvidyalaxmi.co.in/.",
    },
    31: {
        "description": "Central Government small savings scheme for the girl child offering tax-free interest (8.2% p.a.) to build a long-term corpus for education and marriage.",
        "objectives": "Encourage parents to build dedicated financial savings for their daughter's future education and security.",
        "application_process": "Open a Sukanya Samriddhi account at an authorized Post Office or participating commercial bank branch (https://www.indiapost.gov.in/) with the girl child's birth certificate.",
    },
    34: {
        "description": "Central Government flagship skill certification scheme under the Ministry of Skill Development & Entrepreneurship offering free industry-aligned training.",
        "objectives": "Enable Indian youth to take up industry-relevant skill training that helps secure better livelihoods and employment.",
        "application_process": "Register and browse accredited training centres on the Skill India Digital Hub portal (https://www.skillindiadigital.gov.in/).",
    },
    39: {
        "description": "Tamil Nadu State student transport welfare scheme providing free bus passes for school and college students traveling to educational institutions.",
        "objectives": "Reduce commuting costs for students and support regular school and college attendance.",
        "application_process": "Student details and pass requests are submitted and processed through the respective school or college via the TN-EMIS / transport system (https://emis.tnschools.gov.in/).",
    },
    41: {
        "description": "Central Government credit-linked subsidy programme implemented by KVIC under the Ministry of MSME offering 15% to 35% margin money subsidy for new micro-enterprises.",
        "objectives": "Generate sustainable self-employment opportunities in rural and urban areas by supporting new micro-enterprises.",
        "application_process": "Submit your online application and project report on the official PMEGP portal (https://pmegp.msme.gov.in/).",
    },
    50: {
        "description": "Central Government financial inclusion mission providing zero-balance Basic Savings Bank Deposit Accounts, RuPay debit cards, and overdraft access.",
        "objectives": "Ensure universal access to formal banking, savings, credit, insurance, and pension services for every household.",
        "application_process": "Visit any participating bank branch or Bank Mitra outlet with valid KYC proof (https://pmjdy.gov.in/).",
    },
    51: {
        "description": "Tamil Nadu State rural housing scheme providing ₹3.50 lakh unit assistance to replace huts with permanent concrete houses.",
        "objectives": "Upgrade rural housing conditions in Tamil Nadu by providing safe, durable concrete homes to eligible families.",
        "application_process": "Applications are identified and processed through local Village Panchayats and the Rural Development & Panchayat Raj Department (https://tnrd.tn.gov.in/).",
    },
    52: {
        "description": "Central Government rural housing scheme under the Ministry of Rural Development providing financial assistance for constructing pucca houses with basic amenities.",
        "objectives": "Provide safe, permanent housing to homeless rural households and families living in kutcha or dilapidated houses.",
        "application_process": "Eligible rural households from SECC/Awaas+ lists are verified through Gram Sabhas and processed on https://pmayg.dord.gov.in/.",
    },
    53: {
        "description": "Central Government urban housing mission under MoHUA supporting affordable home construction, purchase, and beneficiary-led house enhancement in cities and towns.",
        "objectives": "Ensure pucca housing with civic amenities for eligible urban EWS, LIG, and MIG families.",
        "application_process": "Apply online at https://pmay-urban.gov.in/ or through your Municipal / Urban Local Body office.",
    },
    56: {
        "description": "Central Government clean cooking fuel scheme providing deposit-free LPG connections and initial support to eligible adult women from low-income households.",
        "objectives": "Safeguard women's and children's health by replacing traditional polluting cooking fuels with clean LPG.",
        "application_process": "Apply online at https://www.pmuy.gov.in/ or submit an application at a nearby LPG distributor (Indane, HP, Bharatgas) with Aadhaar and ration card.",
    },
    57: {
        "description": "Central Government renewable energy scheme providing subsidies to farmers for installing standalone solar irrigation pumps and grid-connected solar systems.",
        "objectives": "Promote clean solar-powered irrigation, reduce diesel dependence, and increase farmer income.",
        "application_process": "Apply through the State Nodal Agency or check guidelines on the National Portal for PM-KUSUM (https://pmkusum.mnre.gov.in/).",
    },
    59: {
        "description": "Central Government national Unique Disability ID (UDID) initiative creating a unified national database and identity card for Persons with Disabilities.",
        "objectives": "Enable transparent, hassle-free access to central and state disability welfare benefits using a single verified ID card.",
        "application_process": "Apply online on the Swavlamban portal (https://www.swavlambancard.gov.in/) with medical disability certificate and identity documents.",
    },
    67: {
        "description": "Central Government non-contributory pension scheme under NSAP providing monthly financial support to Below Poverty Line (BPL) senior citizens aged 60 and above.",
        "objectives": "Provide basic financial security to destitute elderly citizens living below the poverty line.",
        "application_process": "Apply through your Gram Panchayat, Municipality, or Block office via the NSAP framework (https://nsap.dord.gov.in/).",
    },
    73: {
        "description": "Central Government agricultural credit scheme offering timely short-term crop loans and working capital to farmers at subsidized interest rates.",
        "objectives": "Ensure hassle-free, affordable institutional credit for cultivation, post-harvest needs, and allied farm activities.",
        "application_process": "Apply at a participating commercial, cooperative, or regional rural bank branch or via CSC with land and Aadhaar records (https://www.myscheme.gov.in/).",
    },
    75: {
        "description": "Tamil Nadu State social security scheme providing comprehensive welfare, accident relief, education aid, and pension support to registered farmers and agricultural workers.",
        "objectives": "Protect farming families in Tamil Nadu against financial distress due to accidents, disability, or old age.",
        "application_process": "Register through the Village Administrative Officer (VAO), Taluk Office, or Tamil Nadu Agriculture channels (https://www.tnagrisnet.tn.gov.in/).",
    },
    80: {
        "description": "Tamil Nadu State child nutrition scheme serving free, freshly cooked nutritious morning breakfast on school days to government primary school students.",
        "objectives": "Eliminate classroom hunger, improve child nutrition, and strengthen school attendance among young learners.",
        "application_process": "Provided automatically to enrolled students at participating government primary schools without separate application (https://tnsocialwelfare.tn.gov.in/en/specilisationsnutritious-meal-programme/chief-ministers-breakfast-scheme).",
    },
    84: {
        "description": "Central Government employment portal operated by the Ministry of Labour & Employment connecting job seekers with employers, career counselling, and skill guidance.",
        "objectives": "Provide a unified digital platform for job matching, career guidance, and vocational counselling across India.",
        "application_process": "Register free as a job seeker on the National Career Service portal (https://ncs.gov.in/) with educational and skill details.",
    },
    85: {
        "description": "Central Government national telemedicine platform by the Ministry of Health & Family Welfare enabling free online doctor consultations and e-prescriptions.",
        "objectives": "Expand timely access to specialist and general medical advice across urban and rural India.",
        "application_process": "Register as a patient on https://esanjeevani.mohfw.gov.in/ using your mobile number for online OPD consultation.",
    },
}
