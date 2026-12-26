"""The logic library: a small predicate calculus for every node in four webs.

Each node (movement, law, economic decision, war, technology) carries:
  tenet    plain-language core belief or purpose
  rules    (conclusion, when, unless, but_if) in Catala's rule/exception style:
             base: conclusion is false
             exception 1 (when):   conclusion is true
             exception 2 (unless): conclusion is false   (exception to exception 1)
             exception 3 (but_if): conclusion is true    (exception to exception 2)
  effects  facts the node changes in the world when it happens: atom -> bool, or (bool, duration, at_year)
  demands  facts that, once true, mean the node's demand was met (used to tell "won, became precedent"
           apart from "premise falsified, dogma abandoned")

Condition syntax: atoms joined by & | ! and parentheses. A leading ? marks a contested premise (for
example the petrodollar reading of the Iraq war); the analysis runs with contested premises on and off.

Everything here is hand-authored by an analyst from general historical knowledge. It encodes the stated
logic of each node as a hypothesis to test, not as settled fact. pipeline/logic.py generates the Catala
source (rules/logic_library.catala_en) from this file and simulates it.
"""

START, END = 1770, 2035

ATOMS = {
    # constitutional and social facts
    "confederation_weak": "The national government is weak (Articles of Confederation)",
    "commerce_disorder": "Interstate commerce and debts are in disorder",
    "central_govt_strong": "A strong federal government exists",
    "bill_of_rights": "A Bill of Rights limits federal power",
    "natural_rights_claim": "Claim: all men are created equal with natural rights (Declaration)",
    "taxation_without_representation": "Colonists are taxed without representation",
    "colonial_press_freedom": "Colonial presses can print political pamphlets",
    "slavery_legal": "Slavery is legal",
    "slavery_expanding_west": "Slavery is expanding into new territories",
    "secession": "Southern states have seceded",
    "confederacy_defeated": "The Confederacy has been defeated",
    "reconstruction_ended": "Federal Reconstruction enforcement has ended",
    "segregation_legal": "Racial segregation is legal",
    "black_vote_suppressed": "Black voting is suppressed by law and violence",
    "legal_equality_won": "Federal civil rights law bans discrimination",
    "court_ruled_segregation_unconstitutional": "The Supreme Court has ruled school segregation unconstitutional",
    "affirmative_action_legal": "Race-conscious admissions and hiring are legal",
    "federal_dei_programs": "Federal DEI programs are in force",
    "private_dei_programs": "Private-sector DEI programs are widespread",
    "women_vote": "Women have the vote nationally",
    "women_war_work": "Women did mass war work",
    "alcohol_legal": "Alcohol is legal",
    "alcohol_social_harm": "Heavy drinking is visibly harming families",
    "organized_crime_visible": "Organized crime is visibly profiting from prohibition",
    "religious_revival": "A religious revival is under way",
    "moral_reform_networks": "Church-based moral reform networks exist",
    "secret_society_scandal": "A secret-society scandal is in the news",
    "immigration_surge": "Immigration is surging",
    "catholic_immigration": "Large Catholic immigration",
    "mexican_migration": "Large Mexican migration",
    "asian_exclusion": "Asian immigrants are excluded by law",
    "antisemitic_violence": "Antisemitic violence is in the news",
    "racial_violence_visible": "Racial violence is in the news",
    "urban_unrest": "Urban riots are in the news",
    "police_violence_visible": "Police violence is in the news",
    "police_raid_visible": "Police raids on gay bars are in the news",
    "sexual_harassment_exposed": "Sexual harassment by powerful men is exposed",
    "political_violence_wave": "Assassinations and political violence are in the news",
    "sectional_crisis": "North-South crisis over slavery is acute",
    "border_crisis_claim": "Claim: there is a border crisis",
    "abortion_liberalizing": "States are liberalizing abortion law",
    "abortion_legal_federal": "Abortion is a federal constitutional right",
    "judicial_activism_claim": "Claim: courts are making law",
    "secular_shift": "Public institutions are secularizing (school prayer ruling)",
    "same_sex_marriage_legal": "Same-sex marriage is legal nationally",
    "drug_prohibition": "Drugs are federally prohibited",
    "cannabis_medical_legal": "Medical cannabis is legal in some states",
    "consumer_protection_law": "Federal consumer-safety law exists",
    "environmental_law": "Federal environmental law exists",
    "open_internet_rule": "Federal net neutrality rule is in force",
    "repair_law": "Right-to-repair laws exist",
    "privacy_law": "Consumer data privacy law exists",
    "ai_regulation_federal": "Federal AI safety rules are in force",
    "government_mandate_on_body": "Government vaccine or mask mandates are in force",
    "distrust_of_health_agencies": "Wide distrust of public-health agencies",
    "ethnic_defense_model": "The ethnic anti-defamation organization model exists",
    "third_party_model": "Single-issue third parties have shown a national model",
    # economic and fiscal facts
    "war_debt_high": "Large war debt",
    "public_credit_established": "Federal credit is established",
    "central_bank_exists": "A national central bank exists",
    "federal_reserve": "The Federal Reserve exists",
    "war_finance_chaos": "War finance is in chaos",
    "war_finance_need": "Wartime finance is needed",
    "fiat_money_issued": "Unbacked paper money is in circulation",
    "currency_gold_backed": "The dollar is convertible to gold or specie at home",
    "dollar_gold_link": "Foreign governments can convert dollars to gold",
    "fiat_dollar": "The dollar is a pure fiat currency",
    "dollar_reserve_currency": "The dollar is the world reserve currency",
    "petrodollar": "Oil is priced and settled in dollars",
    "petrodollar_challenged": "An oil exporter moved to non-dollar oil sales",
    "dollar_reserve_challenged": "The dollar's reserve role is openly challenged",
    "sanctions_weaponized": "Dollar sanctions are used against a major power",
    "money_supply_tight": "Money is tight and prices are falling",
    "silver_demonetized": "Silver is demonetized",
    "farm_distress": "Farmers are in distress",
    "labor_exploited": "Industrial workers are exploited",
    "labor_unrest": "Strikes and labor unrest",
    "union_rights_legal": "Union rights are protected by law",
    "monopoly_power": "Trusts and monopolies dominate industries",
    "antitrust_law": "Federal antitrust law exists",
    "income_tax": "A federal income tax exists",
    "financial_crisis": "A financial crisis is under way",
    "bank_runs": "Bank runs are under way",
    "central_bank_demand": "Bankers and reformers demand a central bank",
    "unemployment_high": "Unemployment is high",
    "inflation_high": "Inflation is high",
    "interest_rates_high": "Interest rates are high",
    "interest_cost_high": "Federal interest costs are high",
    "debt_to_gdp_high": "Federal debt is high relative to GDP",
    "federal_regulation_expanding": "Federal regulation is expanding",
    "banking_separated": "Commercial and investment banking are separated",
    "deposit_insurance": "Federal deposit insurance exists",
    "credit_directed_by_central_bank": "The central bank is steering credit or pegging rates (window-guidance-style)",
    "credit_control_power": "The executive has legal power to direct credit",
    "fed_independent": "The Fed sets rates independently of Treasury",
    "us_war_creditor": "The US is the world's creditor after a war",
    "gold_outflow": "Gold is draining from US reserves",
    "wage_price_controls": "Wage and price controls are in force",
    "dollar_stability_priority": "Claim: dollar stability and reserve status come first",
    "deregulation": "Financial deregulation is under way",
    "financial_risk_buildup": "Leverage and risk are building in finance",
    "corporate_fraud_exposed": "Major corporate accounting fraud is exposed",
    "corporate_controls_law": "Federal corporate-controls law exists",
    "terrorism_insurance_gap": "Insurers will not cover terrorism risk",
    "terrorism_backstop": "Federal terrorism insurance backstop exists",
    "bank_bailouts": "Banks were bailed out",
    "qe_balance_sheet": "The Fed is buying bonds at scale (QE)",
    "federal_spending_surge": "Federal spending is surging",
    "financial_regulation_tightened": "Post-crisis financial regulation is tightened",
    "esg_mandates": "ESG mandates are mainstream in finance",
    "electronic_money": "Money moves electronically between banks",
    "instant_digital_money": "Instant digital payments exist",
    "stablecoin_framework": "Federal stablecoin law exists",
    "climate_policy_federal": "Federal climate policy is in force",
    "renewable_buildout": "Federally subsidized renewable buildout",
    "great_power_rivalry_china": "US-China great-power rivalry",
    "wartime_mobilization_econ": "The economy is mobilized for war",
    # war and security facts
    "us_shipping_attacked": "US shipping or sailors are attacked",
    "manifest_destiny": "Claim: Manifest Destiny",
    "territory_disputed": "Territory on the border is disputed",
    "territory_gained": "The US gained new territory",
    "maine_sunk": "The USS Maine has exploded",
    "overseas_empire": "The US holds overseas colonies",
    "european_power_in_hemisphere": "A European power holds colonies in the hemisphere",
    "foreign_war_abroad": "A major war is under way abroad",
    "foreign_attack_on_us": "The US has been attacked",
    "communism_threat": "Communism is a live threat",
    "military_industrial_base": "A permanent military-industrial base exists",
    "nuclear_weapons": "Nuclear weapons exist",
    "cold_war_image": "US image abroad matters in the Cold War",
    "war_draft_active": "A military draft is active",
    "war_casualties_high": "War casualties are high",
    "oil_supply_threatened": "Oil supply is threatened",
    "us_unipolar": "The US is the sole superpower",
    "terrorism_concept": "Terrorism is an international legal concept",
    "terrorism_designation_tool": "The US can designate foreign terrorist organizations",
    "terrorism_threat_declared": "A terrorism threat is officially declared",
    "war_on_terror": "The war on terror is under way",
    "surveillance_expanded": "Domestic surveillance powers expanded",
    "surveillance_revealed": "Mass surveillance is revealed",
    "wmd_claim": "Claim: an enemy has weapons of mass destruction",
    "cartels_designated_terrorist": "Drug cartels are designated terrorist organizations",
    "drug_war": "A federal war on drugs is declared",
    # technology and science facts
    "textile_demand": "World demand for cotton textiles",
    "farm_labor_scarce": "Farm labor is scarce",
    "cotton_profitable": "Cotton is highly profitable",
    "slave_labor_demand": "Demand for enslaved labor is rising",
    "mass_pamphleteering": "Mass pamphleteering",
    "mass_print_media": "Cheap mass newspapers",
    "telegraph": "The telegraph",
    "railroads_expanding": "Railroads are expanding",
    "railroads_national": "A national railroad network",
    "mechanized_farming": "Mechanized farming",
    "secular_modernism": "Scientific modernism challenges scripture (Darwin)",
    "oil_economy": "An oil economy",
    "industrial_agriculture": "Industrial agriculture on synthetic fertilizer",
    "petrochemicals": "Petrochemical industry (plastics, solvents)",
    "synthetic_drugs": "Synthetic pharmaceuticals",
    "electrification": "Electric power grid",
    "automobile_mass": "Mass automobiles",
    "broadcast_radio": "Mass broadcast radio",
    "broadcast_tv": "Mass broadcast television",
    "synthetic_pesticides": "Synthetic pesticides in agriculture",
    "chemical_in_food_supply": "Synthetic chemicals in the food supply",
    "environmental_harm_visible": "Environmental harm is documented and visible",
    "computing_era": "Electronic computing",
    "networked_computing": "Networked computing",
    "personal_computing": "Personal computers",
    "internet": "The public internet",
    "social_media": "Social media",
    "big_tech_power": "Big Tech dominates communication",
    "smartphones": "Smartphones",
    "manufacturer_lockin": "Manufacturers lock devices against repair",
    "mental_health_crisis_youth": "Youth mental-health crisis",
    "crypto_alt_money": "Cryptocurrency as alternative money",
    "climate_science_consensus": "Scientific consensus on climate change",
    "oral_contraceptive": "The birth-control pill",
    "glyphosate_in_use": "Glyphosate herbicide in wide use",
    "agricultural_chemical_dependency": "Agriculture depends on glyphosate-tolerant crops",
    "chronic_disease_rising": "Chronic disease and obesity rising",
    "opioid_crisis": "Opioid addiction crisis",
    "fentanyl_deaths": "Mass fentanyl overdose deaths",
    "pandemic": "A pandemic is under way",
    "mrna_vaccines": "mRNA vaccines",
    "glp1_drugs": "GLP-1 obesity drugs",
    "ai_capability_frontier": "Frontier AI models",
    "tech_displaces_jobs": "Technology is displacing jobs",
    "energy_demand_surge": "Electricity demand surging from data centers",
    "ai_chip_dependency": "Dependence on Taiwan-made AI chips",
}

INITIAL = ["confederation_weak", "commerce_disorder", "slavery_legal", "alcohol_legal", "alcohol_social_harm",
           "natural_rights_claim", "taxation_without_representation", "colonial_press_freedom", "textile_demand",
           "currency_gold_backed", "european_power_in_hemisphere", "farm_labor_scarce"]

NODES = []


def N(id, web, year, tenet, rules, effects=None, name=None, kind=None, demands=None, sources=None):
    NODES.append(dict(id=id, web=web, year=year, tenet=tenet, rules=rules, effects=effects or {}, name=name,
                      kind=kind, demands=demands or {}, sources=sources or []))


S, E, W, T = "social", "economic", "war", "tech"

# ============================== SOCIAL MOVEMENTS, EVENTS AND LAWS ==============================
N("great_awakening", S, 1800.0, "Personal conversion and moral perfection of society.",
  [("society_must_be_perfected", "natural_rights_claim")],
  {"religious_revival": True, "moral_reform_networks": (True, None, 1815)}, name="Second Great Awakening", kind="event")
N("fed", S, 1787.0, "A strong national government with taxing power, national commerce and an independent judiciary protects liberty better than thirteen weak states.",
  [("strong_union_needed", "confederation_weak & commerce_disorder")],
  {"central_govt_strong": (True, None, 1788.5), "confederation_weak": (False, None, 1788.5), "commerce_disorder": (False, None, 1790)},
  demands={"central_govt_strong": True})
N("antifed", S, 1787.1, "Concentrated federal power threatens liberty. Power belongs close to the people, and no constitution is safe without a bill of rights.",
  [("federal_power_threatens_liberty", "strong_union_needed & !bill_of_rights")],
  {"bill_of_rights": (True, None, 1791.9)}, demands={"bill_of_rights": True})
N("temper", S, 1808.0, "Drink ruins families and souls. Voluntary abstinence, then law, should end it.",
  [("drinking_is_social_ruin", "alcohol_legal & alcohol_social_harm & religious_revival")])
N("morgan", S, 1826.7, "A critic of Freemasonry disappears; Masons are accused of a cover-up.",
  [("masonic_coverup_alleged", "natural_rights_claim & mass_pamphleteering")], {"secret_society_scandal": (True, 8)}, kind="event", name="Morgan affair (1826)")
N("antimason", S, 1826.8, "Secret fraternal oaths corrupt courts and government; Masons should be barred from office.",
  [("secret_societies_corrupt", "secret_society_scandal")], {"third_party_model": (True, None, 1831.7)})
N("aboli", S, 1830.9, "Slavery is a sin and a violation of natural rights. Emancipation must be immediate.",
  [("slavery_must_end", "slavery_legal & natural_rights_claim & religious_revival")], demands={"slavery_legal": False})
N("nativ", S, 1843.5, "Catholic immigrants owe loyalty to Rome and threaten republican self-government.",
  [("immigrants_threaten_republic", "immigration_surge & catholic_immigration")])
N("freesoil", S, 1848.6, "Free labor and free soil: slavery must not spread into the West, even if it survives in the South.",
  [("slavery_must_not_expand", "slavery_expanding_west & slavery_must_end")], demands={"slavery_expanding_west": False})
N("suffrage", S, 1848.55, "Women are equal citizens and must have the vote.",
  [("women_must_vote", "!women_vote & natural_rights_claim & moral_reform_networks")], demands={"women_vote": True})
N("johnbrown", S, 1859.8, "Armed action against slavery is justified.",
  [("armed_abolition_justified", "slavery_must_end & slavery_expanding_west")], {"sectional_crisis": (True, 2)}, kind="event")
N("lostcause", S, 1865.6, "The Confederacy fought honorably for states' rights; Reconstruction is tyranny.",
  [("confederacy_honorable_claim", "confederacy_defeated & federal_power_threatens_liberty")])
N("recon_amend", S, 1865.9, "Slavery is abolished; freedmen are citizens with equal protection and the vote.",
  [("freedmen_are_citizens", "confederacy_defeated & slavery_must_end")],
  {"slavery_legal": False}, name="13th-15th Amendments (1865-70)", kind="law")
N("grange", S, 1867.9, "Railroads and tight money exploit farmers; cooperatives and regulation must check them.",
  [("farmers_exploited_by_rails_and_money", "farm_distress & money_supply_tight & railroads_expanding")],
  demands={"money_supply_tight": False})
N("knights", S, 1869.9, "Workers need one big union to win fair wages and hours.",
  [("workers_need_collective_power", "labor_exploited & !union_rights_legal")], demands={"union_rights_legal": True})
N("compromise1877", S, 1877.2, "Northern patience with Reconstruction is spent; home rule returns to the South.",
  [("home_rule_restored", "confederacy_honorable_claim & financial_crisis")],
  {"reconstruction_ended": True}, name="End of Reconstruction (1877)", kind="law")
N("asl", S, 1893.4, "The saloon is the root of crime and poverty; outlaw it by constitutional amendment.",
  [("saloon_must_be_banned", "drinking_is_social_ruin & alcohol_legal")], demands={"alcohol_legal": False})
N("progress", S, 1890.1, "Experts and regulation must tame monopoly, corruption and unsafe industry.",
  [("government_must_regulate_monopoly", "monopoly_power & (farmers_exploited_by_rails_and_money | labor_exploited) & mass_print_media")],
  {"federal_regulation_expanding": (True, None, 1906)})
N("jimcrow", S, 1896.4, "Separate but equal: racial segregation by state law is constitutional.",
  [("segregation_upheld", "confederacy_honorable_claim & reconstruction_ended")],
  {"segregation_legal": True, "black_vote_suppressed": True}, name="Jim Crow laws and Plessy v. Ferguson (1896)", kind="law")
N("kishinev", S, 1903.3, "Violence against Jews abroad and bias at home demand organized defense.",
  [("jews_need_organized_defense", "antisemitic_violence | immigration_surge")], kind="event", name="Kishinev pogrom (1903)")
N("jewdef", S, 1903.6, "Organized, professional defense against antisemitism through law, lobbying and education.",
  [("anti_defamation_needed", "jews_need_organized_defense & immigration_surge")], {"ethnic_defense_model": True})
N("springfield1908", S, 1908.6, "Mob violence against Black citizens.",
  [("racial_terror", "segregation_legal & black_vote_suppressed")], {"racial_violence_visible": (True, 3)}, kind="event", name="Springfield race riot (1908)")
N("naacp", S, 1909.1, "Equal citizenship must be won through courts, publicity and law.",
  [("equal_citizenship_must_be_litigated", "segregation_legal & racial_violence_visible & natural_rights_claim")],
  demands={"segregation_legal": False})
N("fundam", S, 1910.5, "Scripture is literally true; modernist theology and evolution must be resisted.",
  [("modernism_threatens_faith", "secular_modernism & mass_print_media")])
N("suffrage19", S, 1920.6, "Women vote nationally.",
  [("women_vote_won", "women_must_vote & women_war_work")], {"women_vote": True}, name="19th Amendment (1920)", kind="law")
N("prohib18", S, 1919.04, "Prohibition is national law.",
  [("prohibition_enacted", "saloon_must_be_banned & income_tax")],
  {"alcohol_legal": (False, None, 1920.04), "organized_crime_visible": (True, None, 1923)}, name="18th Amendment: Prohibition (1919)", kind="law")
N("redscare", S, 1919.3, "Radicals and foreign Bolsheviks threaten the nation and must be purged.",
  [("radicals_threaten_nation", "communism_threat & labor_unrest")])
N("mexam", S, 1921.0, "Mexican Americans are loyal citizens entitled to equal schools and juries.",
  [("mexican_americans_need_civic_defense", "mexican_migration & segregation_legal & ethnic_defense_model")])
N("jacl", S, 1923.5, "Nisei are Americans; prove loyalty and fight exclusion through civic organization.",
  [("nisei_need_civic_defense", "asian_exclusion & ethnic_defense_model")])
N("repeal21", S, 1933.92, "Prohibition failed; repeal it to cut crime and raise tax revenue.",
  [("prohibition_failed", "!alcohol_legal & organized_crime_visible & unemployment_high")],
  {"alcohol_legal": True, "organized_crime_visible": False}, name="21st Amendment: Repeal (1933)", kind="law")
N("amfirst", S, 1940.7, "America should stay out of foreign wars that do not threaten it directly.",
  [("stay_out_of_foreign_war", "foreign_war_abroad & broadcast_radio", "foreign_attack_on_us")])
N("brown", S, 1954.38, "Separate is inherently unequal.",
  [("segregation_unconstitutional", "equal_citizenship_must_be_litigated & cold_war_image")],
  {"court_ruled_segregation_unconstitutional": True}, name="Brown v. Board of Education (1954)", kind="law")
N("massres", S, 1954.6, "Federal desegregation is unconstitutional tyranny; resist it through every lawful and political means.",
  [("segregation_must_be_defended", "court_ruled_segregation_unconstitutional & confederacy_honorable_claim", "legal_equality_won")])
N("templ", S, 1955.5, "A separate, egalitarian community under a prophetic leader can escape a corrupt racist society.",
  [("withdraw_into_community", "segregation_legal & religious_revival")])
N("civilrights", S, 1955.9, "Nonviolent direct action and law must end segregation now.",
  [("segregation_must_end_now", "segregation_legal & court_ruled_segregation_unconstitutional & broadcast_tv")],
  demands={"legal_equality_won": True})
N("davids", S, 1959.5, "The end times are near; a prophet will reveal the seals.",
  [("apocalypse_imminent", "nuclear_weapons & religious_revival")])
N("goldwater", S, 1960.7, "Limited government at home and victory over communism abroad.",
  [("limited_government_and_anticommunism", "communism_threat & federal_regulation_expanding")])
N("engel", S, 1962.5, "Government-led school prayer violates the Establishment Clause.",
  [("no_state_prayer", "secular_modernism")], {"secular_shift": True}, name="Engel v. Vitale: school prayer ruling (1962)", kind="law")
N("environ", S, 1962.9, "Nature must be protected by law from industrial poisons.",
  [("nature_must_be_protected_by_law", "environmental_harm_visible & synthetic_pesticides")],
  {"environmental_law": (True, None, 1970)}, demands={"environmental_law": True})
N("cra1964", S, 1964.5, "Discrimination in public life, work and voting is illegal.",
  [("civil_rights_enacted", "segregation_must_end_now & broadcast_tv")],
  {"legal_equality_won": True, "segregation_legal": False, "black_vote_suppressed": (False, None, 1965.6),
   "affirmative_action_legal": (True, None, 1965.7)}, name="Civil Rights Act, Voting Rights Act, EO 11246 (1964-65)", kind="law")
N("antiwar", S, 1965.3, "The Vietnam War is unjust; end the draft and the war.",
  [("war_is_unjust", "war_draft_active & war_casualties_high", "foreign_attack_on_us")])
N("nader", S, 1965.9, "Corporations sell unsafe products; consumers need federal protection.",
  [("consumers_need_protection", "automobile_mass & broadcast_tv & !consumer_protection_law")],
  {"consumer_protection_law": (True, None, 1966.7)}, demands={"consumer_protection_law": True})
N("watts1965", S, 1965.6, "Urban riots over policing and poverty.",
  [("urban_rebellion", "legal_equality_won & police_violence_visible | legal_equality_won")], {"urban_unrest": (True, 4)}, kind="event", name="Watts uprising (1965)")
N("blackpower", S, 1966.5, "Legal integration is not enough; Black communities need power, pride and self-determination.",
  [("integration_insufficient", "legal_equality_won & urban_unrest")])
N("abortreform", S, 1967.3, "Abortion law should be reformed for health and choice.",
  [("abortion_reform_justified", "oral_contraceptive")], {"abortion_liberalizing": (True, 6)}, name="State abortion reform laws (1967)", kind="law")
N("prolife", S, 1967.6, "Unborn life is human life and must be protected by law.",
  [("unborn_must_be_protected", "abortion_liberalizing | abortion_legal_federal")], demands={"abortion_legal_federal": False})
N("commune", S, 1967.5, "Drop out of a violent, materialist society into communal life.",
  [("drop_out_of_mainstream", "war_is_unjust & oral_contraceptive")])
N("king1968", S, 1968.26, "Martyrdom of the civil rights leader.",
  [("martyrdom", "segregation_must_end_now")], {"political_violence_wave": (True, 4)}, kind="event", name="Assassination of Martin Luther King Jr. (1968)")
N("chicano", S, 1965.7, "Chicano self-determination; farmworkers and students must organize and litigate.",
  [("chicano_power", "segregation_must_end_now & labor_exploited & ethnic_defense_model")])
N("weather", S, 1969.5, "Only revolutionary violence can stop imperialist war and racism.",
  [("revolution_required", "war_is_unjust & political_violence_wave")])
N("stonewall", S, 1969.5, "Resisting police raids on gay bars.",
  [("resist_raids", "drop_out_of_mainstream")], {"police_raid_visible": (True, 2)}, kind="event", name="Stonewall uprising (1969)")
N("gayrts", S, 1969.8, "Gay people are equal citizens; end persecution and win legal equality.",
  [("lgbt_equality_claim", "police_raid_visible & drop_out_of_mainstream")], demands={"same_sex_marriage_legal": True})
N("csa1970", S, 1970.8, "Drugs are a threat to order; classify and prohibit them federally.",
  [("drugs_must_be_controlled", "drop_out_of_mainstream")], {"drug_prohibition": True}, name="Controlled Substances Act (1970)", kind="law")
N("canna", S, 1970.9, "Cannabis prohibition is unjust and does more harm than the drug.",
  [("drug_war_unjust", "drug_prohibition & drop_out_of_mainstream")],
  {"cannabis_medical_legal": (True, None, 1996.85)}, demands={"cannabis_medical_legal": True})
N("libert", S, 1971.95, "The state is coercion; free markets and sound money protect liberty.",
  [("state_is_coercion", "wage_price_controls | (fiat_dollar & limited_government_and_anticommunism)")])
N("roe", S, 1973.05, "Abortion is a constitutional right.",
  [("abortion_right", "abortion_liberalizing & women_vote & oral_contraceptive")],
  {"abortion_legal_federal": True, "judicial_activism_claim": True}, name="Roe v. Wade (1973)", kind="law")
N("colorblind", S, 1978.5, "The Constitution is colorblind; race-conscious remedies are discrimination.",
  [("law_must_be_colorblind", "affirmative_action_legal & legal_equality_won & limited_government_and_anticommunism")],
  demands={"affirmative_action_legal": False})
N("moralmaj", S, 1979.4, "America must return to God and traditional family morality through politics.",
  [("nation_must_return_to_faith", "secular_shift & abortion_legal_federal & modernism_threatens_faith & broadcast_tv")])
N("whiterts", S, 1980.5, "White people need their own civil-rights organization (stayed marginal).",
  [("whites_need_group_advocacy", "ethnic_defense_model & affirmative_action_legal & segregation_must_be_defended")])
N("fedsoc", S, 1980.9, "Judges must follow the original meaning of the Constitution, not make policy.",
  [("judges_must_follow_original_meaning", "judicial_activism_claim & limited_government_and_anticommunism")])
N("psyched", S, 1986.3, "Psychedelics are medicine; research and decriminalize them.",
  [("psychedelics_are_medicine", "drug_war_unjust & drug_prohibition")])
N("netneut", S, 2006.3, "Internet carriers must not discriminate among content.",
  [("open_internet_must_be_protected", "internet & !open_internet_rule")],
  {"open_internet_rule": (True, None, 2015.15)}, demands={"open_internet_rule": True})
N("teaparty", S, 2009.15, "Bailouts and federal spending threaten liberty; return to constitutional limits.",
  [("government_spending_threatens_liberty", "bank_bailouts & federal_spending_surge & state_is_coercion")])
N("repair", S, 2010.5, "Owners should be able to repair what they buy.",
  [("owners_must_be_able_to_repair", "manufacturer_lockin & !repair_law")], {"repair_law": (True, None, 2023.4)}, demands={"repair_law": True})
N("obergefell", S, 2015.49, "Same-sex couples have the right to marry.",
  [("marriage_equality", "lgbt_equality_claim & social_media")], {"same_sex_marriage_legal": True}, name="Obergefell v. Hodges (2015)", kind="law")
N("occupy", S, 2011.7, "Finance has captured democracy; the 99% must reclaim it.",
  [("finance_captured_democracy", "bank_bailouts & unemployment_high")])
N("trayvon", S, 2013.53, "Acquittal in the killing of an unarmed Black teenager.",
  [("injustice_viral", "social_media & legal_equality_won")], {"police_violence_visible": (True, 3)}, kind="event", name="Zimmerman acquittal (2013)")
N("blm", S, 2013.6, "Police violence against Black people is systemic and must end.",
  [("police_violence_systemic", "police_violence_visible & social_media & legal_equality_won")])
N("privacy", S, 2013.5, "Mass data collection must be limited by law.",
  [("surveillance_must_be_limited", "surveillance_revealed & internet")], {"privacy_law": (True, None, 2018.5)}, demands={"privacy_law": True})
N("sunrise", S, 2017.5, "Climate change is an emergency; a Green New Deal must transform the economy.",
  [("climate_emergency", "climate_science_consensus & !climate_policy_federal & social_media")])
N("weinstein", S, 2017.77, "Exposure of serial harassment by a powerful producer.",
  [("harassment_exposed", "social_media")], {"sexual_harassment_exposed": (True, 2)}, kind="event", name="Weinstein reports (2017)")
N("metoo", S, 2017.8, "Sexual harassment must be exposed and punished.",
  [("harassment_must_be_exposed", "sexual_harassment_exposed & social_media")])
N("fccrepeal", S, 2017.95, "Light-touch regulation of internet carriers.",
  [("deregulate_isps", "government_spending_threatens_liberty & open_internet_rule")], {"open_internet_rule": False}, name="FCC repeals net neutrality (2017)", kind="law")
N("floyd2020", S, 2020.4, "The killing of George Floyd.",
  [("martyrdom_2020", "police_violence_systemic")], {"police_violence_visible": (True, 2), "private_dei_programs": (True, None, 2020.6),
   "federal_dei_programs": (True, None, 2021.1)}, kind="event", name="Murder of George Floyd (2020)")
N("antiesg", S, 2021.4, "ESG is political capture of capital; states must protect fossil and firearm industries.",
  [("esg_is_political_capture", "esg_mandates & government_spending_threatens_liberty")])
N("dobbs", S, 2022.48, "Abortion is returned to the states.",
  [("abortion_to_states", "nation_must_return_to_faith & judges_must_follow_original_meaning & abortion_legal_federal")],
  {"abortion_legal_federal": False}, name="Dobbs v. Jackson (2022)", kind="law")
N("sffa", S, 2023.49, "Race-conscious admissions violate equal protection.",
  [("admissions_colorblind", "law_must_be_colorblind & judges_must_follow_original_meaning")],
  {"affirmative_action_legal": False}, name="SFFA v. Harvard (2023)", kind="law")
N("aieo2023", S, 2023.83, "Frontier AI must be tested and reported to government.",
  [("ai_must_be_governed", "ai_capability_frontier")], {"ai_regulation_federal": True}, name="Federal AI executive order (2023)", kind="law")
N("maha", S, 2024.7, "Chemicals in food and over-medication are making Americans sick; health agencies are captured.",
  [("food_system_is_harmful", "chemical_in_food_supply & chronic_disease_rising & distrust_of_health_agencies"),
   ("glyphosate_must_be_restricted", "food_system_is_harmful & glyphosate_in_use", "agricultural_chemical_dependency")],
  name="MAHA (Make America Healthy Again)")
N("deieo2025", S, 2025.06, "Federal DEI programs end; colorblind enforcement.",
  [("dei_ended", "law_must_be_colorblind & government_spending_threatens_liberty")],
  {"federal_dei_programs": False, "ai_regulation_federal": (False, None, 2025.07)}, name="Executive orders ending DEI and the AI order (Jan 2025)", kind="law")
N("border2021", S, 2021.5, "Record border crossings.",
  [("border_surge", "unemployment_high | pandemic")], {"immigration_surge": (True, 3), "border_crisis_claim": True}, kind="event", name="Border crossings surge (2021-23)")

# Emerging (2025-26) movements from the forecast list: evaluated against today's world, no effects
EMERGING = [
    ("e_superfund", "Polluters must pay for climate damage.", "climate_emergency & oil_economy & !climate_policy_federal"),
    ("e_nature", "Ecosystems should have legal standing to sue.", "environmental_harm_visible & climate_emergency"),
    ("e_siting", "Utility-scale renewables threaten local land and control.", "renewable_buildout & government_spending_threatens_liberty"),
    ("e_commsolar", "Clean energy access is an equity issue.", "renewable_buildout & finance_captured_democracy"),
    ("e_datacenter", "Data centers drain local power and water.", "energy_demand_surge"),
    ("e_aisafety", "Frontier AI needs testing and liability before deployment.", "ai_capability_frontier & !ai_regulation_federal"),
    ("e_algaudit", "Automated decisions discriminate and must be audited.", "ai_capability_frontier & legal_equality_won"),
    ("e_kids", "Platforms harm children; impose duty of care and age checks.", "social_media & smartphones & mental_health_crisis_youth"),
    ("e_repair", "Extend repair rights to more products.", "repair_law & manufacturer_lockin"),
    ("e_creators", "AI training takes creative work without consent or pay.", "ai_capability_frontier & internet"),
    ("e_medfreedom", "Mandates violate bodily autonomy and informed consent.", "government_mandate_on_body | distrust_of_health_agencies"),
    ("e_psychther", "Supervised psychedelic therapy should be legal.", "drug_war_unjust & cannabis_medical_legal"),
    ("e_pbm", "Drug-pricing middlemen rig prices.", "synthetic_drugs & glp1_drugs & monopoly_power"),
    ("e_food", "Food dyes and ultra-processed foods must be restricted.", "food_system_is_harmful & chronic_disease_rising"),
    ("e_repro", "Abortion access must be restored by state ballot.", "!abortion_legal_federal & women_vote"),
    ("e_ivf", "Embryos are persons under law.", "nation_must_return_to_faith & !abortion_legal_federal"),
    ("e_wellness", "Mainstream medicine and media lie; trust intuition and alternative healers.", "distrust_of_health_agencies & social_media"),
    ("e_whiteid", "White Americans need an explicit group-advocacy organization (hypothesis H1).", "whites_need_group_advocacy & (affirmative_action_legal | federal_dei_programs)"),
    ("e_antidei", "Race-conscious programs discriminate against majority-group plaintiffs.", "law_must_be_colorblind & private_dei_programs"),
    ("e_euroeth", "European-heritage groups need anti-defamation and representation advocacy.", "ethnic_defense_model & social_media"),
]
for _id, _t, _w in EMERGING:
    N(_id, S, 2025.8, _t, [("c_" + _id[2:], _w)], kind="emerging")

# ============================== ECONOMIC AND FISCAL DECISIONS ==============================
N("hamilton", E, 1790.9, "Assume the states' war debts and charter a national bank so the union has credit.",
  [("national_credit_required", "war_debt_high & central_govt_strong")],
  {"central_bank_exists": (True, None, 1791.15), "public_credit_established": True}, name="Hamilton: debt assumption and First Bank (1790-91)")
N("bank1811", E, 1811.2, "A national bank is unconstitutional concentration of power.",
  [("bank_unconstitutional", "federal_power_threatens_liberty & central_bank_exists")],
  {"central_bank_exists": False}, name="First Bank charter lapses (1811)")
N("bank1816", E, 1816.3, "War finance chaos proves a national bank is needed.",
  [("bank_needed_again", "war_finance_chaos & !central_bank_exists")], {"central_bank_exists": True}, name="Second Bank of the United States (1816)")
N("jackson1832", E, 1832.52, "The Bank is a monster of privilege; kill it.",
  [("bank_is_monster", "central_bank_exists & federal_power_threatens_liberty")],
  {"central_bank_exists": (False, None, 1836.2), "financial_crisis": (True, 5, 1837.4)}, name="Jackson's Bank veto (1832)")
N("legaltender", E, 1862.15, "Print greenbacks to pay for the war.",
  [("print_money_for_war", "war_finance_need & !central_bank_exists")],
  {"fiat_money_issued": True, "currency_gold_backed": False}, name="Legal Tender Act: greenbacks (1862)")
N("contraction", E, 1866.3, "Retire the greenbacks and return to hard money.",
  [("contract_currency", "fiat_money_issued & !secession")],
  {"money_supply_tight": (True, 30), "farm_distress": (True, 30)}, name="Contraction Act retires greenbacks (1866)")
N("coinage1873", E, 1873.1, "Silver is demonetized; gold alone is money.",
  [("gold_only", "money_supply_tight & fiat_money_issued")], {"silver_demonetized": True}, name="Coinage Act demonetizes silver (1873)")
N("panic1873", E, 1873.7, "Railroad speculation collapses.",
  [("crash_1873", "railroads_expanding & money_supply_tight")],
  {"financial_crisis": (True, 6), "labor_unrest": (True, 5)}, name="Panic of 1873")
N("resumption", E, 1879.0, "Return to gold convertibility.",
  [("resume_specie", "fiat_money_issued & silver_demonetized")], {"currency_gold_backed": True, "fiat_money_issued": False}, name="Specie resumption (1879)")
N("trusts", E, 1882.0, "Combine competitors into trusts for scale and control.",
  [("consolidate_industry", "oil_economy & railroads_national")], {"monopoly_power": True}, name="Standard Oil Trust and the trust era (1882)")
N("sherman", E, 1890.5, "Combinations in restraint of trade are illegal.",
  [("break_up_trusts", "monopoly_power & government_must_regulate_monopoly")], {"antitrust_law": True}, name="Sherman Antitrust Act (1890)")
N("panic1893", E, 1893.3, "Depression of the 1890s.",
  [("crash_1893", "money_supply_tight & railroads_national")],
  {"financial_crisis": (True, 4), "unemployment_high": (True, 4), "labor_unrest": (True, 3)}, name="Panic of 1893")
N("goldstd1900", E, 1900.2, "Gold is the sole legal standard.",
  [("gold_standard_formal", "currency_gold_backed & !financial_crisis")], name="Gold Standard Act (1900)")
N("panic1907", E, 1907.8, "A banking panic stopped only by private bankers.",
  [("crash_1907", "!central_bank_exists & monopoly_power")], {"financial_crisis": (True, 1), "central_bank_demand": True}, name="Panic of 1907")
N("incometax", E, 1913.1, "Tax incomes, not just tariffs and liquor.",
  [("tax_incomes", "government_must_regulate_monopoly & farmers_exploited_by_rails_and_money")], {"income_tax": True}, name="16th Amendment: income tax (1913)")
N("fed1913", E, 1913.97, "An elastic currency and lender of last resort managed by a Federal Reserve.",
  [("central_bank_needed", "central_bank_demand & !central_bank_exists")],
  {"central_bank_exists": True, "federal_reserve": True}, name="Federal Reserve Act (1913)")
N("fedwire", E, 1918.5, "Settle bank balances by wire.",
  [("wire_settlement", "federal_reserve & telegraph")], {"electronic_money": True}, name="Fedwire: money moves by wire (1918)")
N("crash1929", E, 1929.82, "Stock market crash and Great Depression.",
  [("crash_1929", "federal_reserve & !deposit_insurance")],
  {"financial_crisis": (True, 4), "bank_runs": (True, 4), "unemployment_high": (True, 12), "farm_distress": (True, 10)}, name="Crash of 1929")
N("newdeal", E, 1933.4, "Insure deposits, separate banking, and regulate finance.",
  [("regulate_finance", "financial_crisis & bank_runs & unemployment_high")],
  {"banking_separated": True, "deposit_insurance": True, "federal_regulation_expanding": True, "bank_runs": False},
  name="New Deal banking: Glass-Steagall and FDIC (1933)")
N("gold1933", E, 1933.3, "Recall private gold and devalue the dollar to fight deflation.",
  [("end_domestic_gold", "financial_crisis & currency_gold_backed")], {"currency_gold_backed": False}, name="Gold recall and Gold Reserve Act (1933-34)")
N("wagner", E, 1935.5, "Workers have the right to organize and bargain.",
  [("protect_unions", "workers_need_collective_power & unemployment_high")], {"union_rights_legal": True}, name="Wagner Act (1935)")
N("fedpeg", E, 1942.3, "The Fed pegs Treasury yields so the war can be financed cheaply.",
  [("peg_rates_for_war", "war_finance_need & federal_reserve")], {"credit_directed_by_central_bank": True}, name="Fed pegs yields for WWII finance (1942)")
N("brettonwoods", E, 1944.55, "The dollar, convertible to gold, anchors the world's currencies.",
  [("dollar_anchors_world", "us_war_creditor & !currency_gold_backed")],
  {"dollar_reserve_currency": True, "dollar_gold_link": True, "dollar_stability_priority": True}, name="Bretton Woods (1944)")
N("accord1951", E, 1951.2, "End the peg; the Fed must fight inflation independently.",
  [("free_the_fed", "inflation_high & credit_directed_by_central_bank")],
  {"credit_directed_by_central_bank": False, "fed_independent": True}, name="Fed-Treasury Accord (1951)")
N("creditcontrol", E, 1969.95, "Give the President standby power to control credit.",
  [("standby_credit_controls", "inflation_high")], {"credit_control_power": True}, name="Credit Control Act (1969)")
N("nixonshock", E, 1971.62, "Close the gold window; impose wage and price controls.",
  [("close_gold_window", "gold_outflow & dollar_gold_link")],
  {"dollar_gold_link": False, "fiat_dollar": True, "wage_price_controls": (True, 3)}, name="Nixon closes the gold window (1971)")
N("ach", E, 1974.0, "Automate bank payments electronically.",
  [("automate_payments", "computing_era & federal_reserve")], {"electronic_money": True}, name="ACH electronic payments (1974)")
N("petrodollar_deal", E, 1974.5, "Oil priced in dollars, surpluses recycled into Treasuries, in exchange for security guarantees.",
  [("recycle_oil_dollars", "fiat_dollar & oil_supply_threatened")],
  {"petrodollar": True, "dollar_stability_priority": True}, name="US-Saudi petrodollar arrangement (1974)")
N("volcker", E, 1979.8, "Crush inflation with high rates to save the dollar.",
  [("crush_inflation", "inflation_high & fiat_dollar & dollar_stability_priority")],
  {"interest_rates_high": (True, 5), "unemployment_high": (True, 2, 1981.5), "farm_distress": (True, 6, 1980.5), "inflation_high": (False, None, 1983)},
  name="Volcker shock (1979)")
N("credit1980", E, 1980.2, "Use emergency credit controls to curb borrowing.",
  [("direct_credit_1980", "credit_control_power & inflation_high")], {"credit_directed_by_central_bank": (True, 0.5)}, name="Carter credit controls (1980)")
N("didmca", E, 1980.25, "Deregulate deposit rates and banking.",
  [("deregulate_banks", "interest_rates_high & state_is_coercion")], {"deregulation": True}, name="DIDMCA deregulation (1980)")
N("iraq_euro", E, 2000.85, "An oil exporter sells oil for euros.",
  [("euro_oil", "petrodollar & sanctions_weaponized | petrodollar")], {"petrodollar_challenged": (True, 3)}, name="Iraq moves oil sales to euros (2000)")
N("glba", E, 1999.87, "Let banks, brokers and insurers merge.",
  [("merge_finance", "deregulation & banking_separated")], {"banking_separated": False, "financial_risk_buildup": True}, name="Gramm-Leach-Bliley (1999)")
N("enron", E, 2001.92, "Corporate accounting fraud collapses a giant.",
  [("fraud_collapse", "deregulation")], {"corporate_fraud_exposed": (True, 2)}, name="Enron collapse (2001)")
N("sox", E, 2002.58, "Executives certify accounts; auditors are regulated.",
  [("certify_accounts", "corporate_fraud_exposed")], {"corporate_controls_law": True}, name="Sarbanes-Oxley (2002)")
N("tria", E, 2002.9, "The federal government backstops terrorism insurance so commerce continues.",
  [("backstop_terror_risk", "terrorism_insurance_gap & terrorism_threat_declared")],
  {"terrorism_backstop": True, "terrorism_insurance_gap": False}, name="Terrorism Risk Insurance Act (2002)")
N("gfc", E, 2008.7, "Housing and derivatives collapse.",
  [("crash_2008", "financial_risk_buildup & !banking_separated")],
  {"financial_crisis": (True, 2), "unemployment_high": (True, 5)}, name="Global financial crisis (2008)")
N("tarp", E, 2008.8, "Rescue the banks and buy bonds to protect the dollar system.",
  [("rescue_banks", "financial_crisis & dollar_stability_priority")],
  {"bank_bailouts": True, "qe_balance_sheet": True, "credit_directed_by_central_bank": (True, 6)}, name="TARP bailout and QE (2008)")
N("arra", E, 2009.13, "Fiscal stimulus to end the recession.",
  [("stimulate", "unemployment_high & financial_crisis")], {"federal_spending_surge": (True, 2)}, name="Recovery Act stimulus (2009)")
N("doddfrank", E, 2010.55, "Tighten regulation so taxpayers never bail out banks again.",
  [("regulate_after_crash", "bank_bailouts & finance_captured_democracy | bank_bailouts")], {"financial_regulation_tightened": True}, name="Dodd-Frank (2010)")
N("paris", E, 2015.95, "Commit to national emissions targets.",
  [("commit_to_climate", "climate_science_consensus")], {"climate_policy_federal": True}, name="Paris Agreement (2015)")
N("paris_exit", E, 2017.42, "Withdraw from climate commitments that burden industry.",
  [("exit_climate_deal", "government_spending_threatens_liberty & oil_economy")], {"climate_policy_federal": False}, name="Paris withdrawal (2017)")
N("tariffs_china", E, 2018.5, "Tariffs and chip export controls to contain China's rise.",
  [("contain_china", "dollar_stability_priority & computing_era")],
  {"great_power_rivalry_china": True, "ai_chip_dependency": (True, None, 2022.8)}, name="Tariff war with China (2018) and chip export controls (2022)")
N("esg", E, 2020.0, "Asset managers use ESG criteria to steer capital.",
  [("steer_capital_green", "climate_emergency & climate_science_consensus")], {"esg_mandates": True}, name="ESG mainstream in asset management (2020)")
N("covidrelief", E, 2020.25, "Unlimited QE and relief payments to stop a collapse.",
  [("flood_liquidity", "unemployment_high & dollar_stability_priority")],
  {"federal_spending_surge": (True, 2), "qe_balance_sheet": True, "inflation_high": (True, 2.5, 2021.4), "debt_to_gdp_high": True}, name="Pandemic QE and relief (2020)")
N("ratehikes", E, 2022.2, "Raise rates fast to defend the dollar's purchasing power.",
  [("hike_rates", "inflation_high & dollar_stability_priority")],
  {"interest_rates_high": True, "interest_cost_high": (True, None, 2023.5)}, name="Fastest Fed rate hikes since 1980 (2022)")
N("ira", E, 2022.62, "Subsidize clean energy at scale.",
  [("subsidize_clean_energy", "climate_emergency & !climate_policy_federal")],
  {"climate_policy_federal": True, "renewable_buildout": True}, name="Inflation Reduction Act (2022)")
N("fednow", E, 2023.55, "Instant payments run by the Fed.",
  [("instant_payments", "electronic_money & crypto_alt_money")], {"instant_digital_money": True}, name="FedNow instant payments (2023)")
N("genius", E, 2025.54, "Regulate dollar stablecoins backed by Treasury bills to extend dollar reach.",
  [("dollar_stablecoins", "crypto_alt_money & dollar_stability_priority & dollar_reserve_challenged")],
  {"stablecoin_framework": True}, name="GENIUS Act stablecoin law (2025)")
N("obbba", E, 2025.51, "Cut clean-energy credits and extend tax cuts.",
  [("cut_climate_credits", "climate_policy_federal & government_spending_threatens_liberty")],
  {"climate_policy_federal": False}, name="2025 budget law phases out clean-energy credits")

# ============================== WARS AND SECURITY ==============================
N("revwar", W, 1775.3, "Taxation without representation violates natural rights; independence is justified.",
  [("independence_justified", "taxation_without_representation & natural_rights_claim & colonial_press_freedom")],
  {"war_debt_high": (True, 12, 1783), "taxation_without_representation": False}, name="American Revolution (1775-83)")
N("war1812", W, 1812.46, "Impressment of sailors and British arming of tribes violate sovereignty.",
  [("war_justified_1812", "us_shipping_attacked & central_govt_strong")],
  {"war_finance_chaos": (True, 4), "us_shipping_attacked": False}, name="War of 1812")
N("impressment", W, 1807.5, "British impressment of American sailors.",
  [("sovereignty_violated", "central_govt_strong")], {"us_shipping_attacked": True}, kind="event", name="Chesapeake affair and impressment (1807)")
N("texas1845", W, 1845.2, "It is America's manifest destiny to overspread the continent.",
  [("manifest_destiny_claim", "cotton_profitable & slavery_expanding_west")],
  {"manifest_destiny": True, "territory_disputed": True}, kind="event", name="Texas annexation and Manifest Destiny (1845)")
N("mexwar", W, 1846.36, "American blood shed on American soil; the war secures the continent.",
  [("war_justified_1846", "manifest_destiny & territory_disputed")],
  {"territory_gained": (True, None, 1848.1), "slavery_expanding_west": True, "territory_disputed": False}, name="Mexican-American War (1846-48)")
N("secession_crisis", W, 1860.9, "A sectional antislavery president threatens slavery; states may secede.",
  [("secession_justified", "slavery_legal & sectional_crisis & cotton_profitable & slavery_must_not_expand")],
  {"secession": True}, kind="event", name="Secession crisis (1860-61)")
N("civilwar", W, 1861.28, "The Union is indivisible; rebellion must be crushed (and, from 1863, slavery ended).",
  [("preserve_union", "secession & central_govt_strong")],
  {"war_finance_need": (True, 4), "war_draft_active": (True, 2, 1863.2), "war_casualties_high": (True, 4),
   "confederacy_defeated": (True, None, 1865.27), "secession": (False, None, 1865.27), "slavery_expanding_west": (False, None, 1865.3)},
  name="Civil War (1861-65)")
N("maine", W, 1898.12, "The Maine exploded in Havana harbor; the yellow press blames Spain.",
  [("remember_the_maine", "european_power_in_hemisphere & mass_print_media")], {"maine_sunk": True}, kind="event", name="USS Maine explosion (1898)")
N("spanam", W, 1898.3, "Remember the Maine: free Cuba and expel Spain from the hemisphere.",
  [("war_justified_1898", "maine_sunk & european_power_in_hemisphere")],
  {"overseas_empire": True, "european_power_in_hemisphere": False}, name="Spanish-American War (1898)")
N("ww1_europe", W, 1914.6, "Great War in Europe; U-boats sink neutral shipping (Lusitania 1915).",
  [("war_in_europe", "central_govt_strong")], {"foreign_war_abroad": (True, 4.4), "us_shipping_attacked": (True, 3, 1915.35)}, kind="event", name="WWI in Europe and the Lusitania (1914-15)")
N("ww1", W, 1917.26, "Make the world safe for democracy; unrestricted submarine war and the Zimmermann telegram leave no choice.",
  [("war_justified_1917", "us_shipping_attacked & foreign_war_abroad")],
  {"war_draft_active": (True, 1.6), "inflation_high": (True, 3), "women_war_work": True, "labor_unrest": (True, 1.5, 1919),
   "war_finance_need": (True, 2)}, name="US enters World War I (1917)")
N("bolshevik", W, 1917.85, "A communist revolution seizes Russia and calls for world revolution.",
  [("world_revolution", "foreign_war_abroad")], {"communism_threat": True}, kind="event", name="Bolshevik Revolution (1917)")
N("ww2_europe", W, 1939.67, "War in Europe and Asia.",
  [("war_in_europe_2", "communism_threat | oil_economy")], {"foreign_war_abroad": (True, 6)}, kind="event", name="WWII begins in Europe (1939)")
N("pearlharbor", W, 1941.93, "A surprise attack on the US fleet.",
  [("attack_on_us_1941", "foreign_war_abroad")], {"foreign_attack_on_us": (True, 1)}, kind="event", name="Pearl Harbor (1941)")
N("ww2", W, 1941.95, "A day that will live in infamy: the attack demands total war.",
  [("war_justified_1941", "foreign_attack_on_us & foreign_war_abroad")],
  {"war_draft_active": (True, 5), "military_industrial_base": True, "war_finance_need": (True, 4), "unemployment_high": False,
   "women_war_work": True, "us_war_creditor": True, "debt_to_gdp_high": (True, 15), "wartime_mobilization_econ": (True, 4)}, name="US in World War II (1941-45)")
N("coldwar", W, 1947.2, "Communism must be contained everywhere.",
  [("containment_required", "communism_threat & nuclear_weapons & dollar_reserve_currency")],
  {"cold_war_image": True, "military_industrial_base": True}, name="Cold War and Truman Doctrine (1947)")
N("korea", W, 1950.48, "Communist aggression must be stopped.",
  [("war_justified_1950", "containment_required")],
  {"war_draft_active": (True, 3), "war_casualties_high": (True, 3), "inflation_high": (True, 1.5)}, name="Korean War (1950-53)")
N("vietnam", W, 1964.6, "After the Gulf of Tonkin, falling dominoes must be stopped.",
  [("war_justified_1964", "containment_required & military_industrial_base")],
  {"war_draft_active": (True, 8.5), "war_casualties_high": (True, 8.5, 1965.2), "federal_spending_surge": (True, 8),
   "inflation_high": (True, 12, 1968), "gold_outflow": (True, 5, 1967)}, name="Vietnam War (1964-73)")
N("drugwar", W, 1971.46, "Drug abuse is public enemy number one.",
  [("drug_war_justified", "drugs_must_be_controlled & drop_out_of_mainstream")], {"drug_war": True}, name="War on Drugs declared (1971)")
N("munich1972", W, 1972.7, "Terrorism is an international problem requiring collective measures.",
  [("terrorism_is_international", "cold_war_image")], {"terrorism_concept": True}, kind="event", name="Munich attack; UN takes up terrorism (1972)")
N("yomkippur", W, 1973.8, "Arab states embargo oil to nations backing Israel.",
  [("oil_weapon", "oil_economy & cold_war_image")], {"oil_supply_threatened": (True, 1), "inflation_high": (True, 9)}, kind="event", name="Yom Kippur War and oil embargo (1973)")
N("iran1979", W, 1979.1, "Revolution in Iran; oil shock and hostage crisis.",
  [("oil_shock_2", "petrodollar & cold_war_image")], {"oil_supply_threatened": (True, 1)}, kind="event", name="Iranian Revolution (1979)")
N("kuwait", W, 1990.6, "Iraq invades Kuwait, threatening Gulf oil.",
  [("gulf_oil_threat", "petrodollar")], {"oil_supply_threatened": (True, 1)}, kind="event", name="Iraq invades Kuwait (1990)")
N("gulfwar", W, 1991.04, "Aggression against Kuwait and Gulf oil must not stand.",
  [("war_justified_1991", "oil_supply_threatened & (containment_required | ?petrodollar)")], {"us_unipolar": (True, None, 1992)}, name="Gulf War (1991)")
N("sovietend", W, 1991.98, "The Soviet Union dissolves.",
  [("cold_war_over", "communism_threat & dollar_reserve_currency")], {"communism_threat": False, "us_unipolar": True}, kind="event", name="Soviet collapse (1991)")
N("aedpa", W, 1996.3, "The government may designate foreign terrorist organizations and ban support to them.",
  [("designate_terrorists", "terrorism_is_international")], {"terrorism_designation_tool": True}, name="AEDPA creates the terrorist designation list (1996)")
N("sept11", W, 2001.69, "Terrorists attack New York and Washington.",
  [("attack_on_us_2001", "terrorism_designation_tool & us_unipolar")],
  {"foreign_attack_on_us": (True, 1), "terrorism_threat_declared": True, "terrorism_insurance_gap": (True, 1.5)}, kind="event", name="September 11 attacks (2001)")
N("afghan", W, 2001.77, "We will fight terror wherever it is: the war on terror.",
  [("war_on_terror_justified", "foreign_attack_on_us & terrorism_threat_declared")],
  {"war_on_terror": (True, None, 2001.8), "surveillance_expanded": True}, name="Afghanistan and the war on terror (2001)")
N("wmd2002", W, 2002.75, "Iraq has weapons of mass destruction.",
  [("wmd_asserted", "war_on_terror")], {"wmd_claim": True}, kind="event", name="WMD claims and the Iraq resolution (2002)")
N("iraq", W, 2003.22, "Disarm Iraq of weapons of mass destruction before it arms terrorists.",
  [("war_justified_2003", "war_on_terror & (wmd_claim | ?petrodollar_challenged)")],
  {"war_casualties_high": (True, 8)}, name="Iraq War (2003)")
N("snowden", W, 2013.43, "Disclosure of mass NSA surveillance.",
  [("surveillance_exposed", "surveillance_expanded & internet")], {"surveillance_revealed": True}, kind="event", name="Snowden disclosures (2013)")
N("ukraine", W, 2022.15, "Russia invades Ukraine; the US arms Ukraine and freezes Russian reserves.",
  [("defend_order_2022", "us_unipolar & dollar_reserve_currency")],
  {"sanctions_weaponized": True, "dollar_reserve_challenged": True, "oil_supply_threatened": (True, 1), "inflation_high": (True, 1)},
  name="Russia-Ukraine war and reserve freeze (2022)")
N("cartel_fto", W, 2025.13, "Cartels are narco-terrorists; designate them and treat them as enemies.",
  [("cartels_are_terrorists", "terrorism_designation_tool & fentanyl_deaths & border_crisis_claim")],
  {"cartels_designated_terrorist": True}, name="Cartels designated terrorist organizations (2025)")
N("iran2025", W, 2025.47, "Strike Iran's nuclear sites before it gets a bomb.",
  [("strike_nuclear_program", "wmd_claim & war_on_terror")], {"oil_supply_threatened": (True, 0.3)}, name="US strikes on Iranian nuclear sites (2025)")
N("boatstrikes", W, 2025.67, "Use military force against designated narco-terrorists at sea.",
  [("force_against_cartels", "cartels_designated_terrorist & war_on_terror_justified")], name="Military strikes on alleged drug boats (2025)")

# ============================== TECHNOLOGY AND SCIENCE ==============================
N("press", T, 1770.0, "Cheap presses spread political pamphlets (Common Sense, 1776).",
  [("pamphlets_spread_ideas", "colonial_press_freedom")], {"mass_pamphleteering": True}, name="Colonial printing press and pamphlets")
N("cottongin", T, 1793.2, "Mechanically clean short-staple cotton.",
  [("adopt_gin", "textile_demand & slavery_legal")],
  {"cotton_profitable": True, "slave_labor_demand": True, "slavery_expanding_west": (True, None, 1820)}, name="Cotton gin (1793)")
N("railroads", T, 1830.5, "Steam railroads move goods and people fast.",
  [("build_rail", "central_govt_strong")], {"railroads_expanding": True}, name="Steam railroads (1830)")
N("pennypress", T, 1833.7, "Steam printing makes newspapers cheap for everyone.",
  [("cheap_news", "mass_pamphleteering")], {"mass_print_media": True}, name="Penny press (1833)")
N("reaper", T, 1834.5, "Mechanical reaper replaces harvest labor.",
  [("mechanize_harvest", "farm_labor_scarce")], {"mechanized_farming": True}, name="Mechanical reaper (1834)")
N("catholicwave", T, 1835.0, "Steamships and famine bring mass Irish and German Catholic immigration.",
  [("mass_migration", "railroads_expanding")], {"immigration_surge": (True, 20, 1840), "catholic_immigration": (True, None, 1840)}, kind="event", name="Steamship-era Catholic immigration (1840s)")
N("telegraph_n", T, 1844.4, "Instant long-distance messages.",
  [("wire_messages", "railroads_expanding")], {"telegraph": True}, name="Telegraph (1844)")
N("oil1859", T, 1859.65, "Drill for petroleum.",
  [("drill_oil", "railroads_expanding")], {"oil_economy": (True, None, 1865)}, name="Drake oil well (1859)")
N("darwin", T, 1859.9, "Species evolve by natural selection.",
  [("evolution", "mass_print_media")], {"secular_modernism": True}, name="Darwin's Origin of Species (1859)")
N("steel", T, 1867.0, "Bessemer steel and factory industry.",
  [("industrialize", "railroads_expanding & oil_economy")], {"labor_exploited": True}, name="Bessemer steel and factory industry (1867)")
N("transcon", T, 1869.4, "A transcontinental railroad unites the market.",
  [("unite_market", "railroads_expanding & territory_gained")], {"railroads_national": True}, name="Transcontinental railroad (1869)")
N("newimmig", T, 1880.0, "Steamships bring Southern and Eastern European and Asian immigrants.",
  [("mass_migration_2", "railroads_national")],
  {"immigration_surge": (True, 44), "asian_exclusion": (True, None, 1882.3), "antisemitic_violence": (True, 2, 1903.3)}, kind="event", name="Great immigration wave (1880-1924)")
N("electric", T, 1882.7, "Central-station electric power.",
  [("electrify", "oil_economy | railroads_national")], {"electrification": True}, name="Electric power grid (1882)")
N("petrochem", T, 1907.5, "Plastics and synthetic drugs from coal tar and oil.",
  [("synthesize", "oil_economy")], {"petrochemicals": True, "synthetic_drugs": True}, name="Petrochemicals: plastics and synthetic drugs (1907)")
N("mexmigr", T, 1910.9, "Railroads and revolution bring Mexican migration north.",
  [("northward_migration", "railroads_national")], {"mexican_migration": True}, kind="event", name="Mexican Revolution migration (1910-20)")
N("haber", T, 1913.5, "Synthetic nitrogen fertilizer.",
  [("fix_nitrogen", "petrochemicals")], {"industrial_agriculture": (True, None, 1920)}, name="Haber-Bosch synthetic fertilizer (1913)")
N("assembly", T, 1913.8, "Assembly-line cars for the mass market.",
  [("mass_cars", "oil_economy & electrification")], {"automobile_mass": True}, name="Assembly-line automobile (1913)")
N("radio", T, 1920.85, "Broadcast radio reaches every home.",
  [("broadcast", "electrification")], {"broadcast_radio": True}, name="Commercial radio (1920)")
N("ddt", T, 1945.5, "Synthetic pesticides from wartime chemistry.",
  [("spray_crops", "petrochemicals & military_industrial_base")], {"synthetic_pesticides": True, "chemical_in_food_supply": True}, name="DDT and synthetic pesticides (1945)")
N("atomic", T, 1945.55, "Atomic bomb.",
  [("build_bomb", "war_finance_need & military_industrial_base")], {"nuclear_weapons": True}, name="Atomic bomb (1945)")
N("transistor", T, 1947.95, "Solid-state electronics.",
  [("solid_state", "military_industrial_base")], {"computing_era": (True, None, 1951)}, name="Transistor (1947)")
N("tv", T, 1948.0, "Television in most homes.",
  [("televise", "broadcast_radio & electrification")], {"broadcast_tv": (True, None, 1955)}, name="Television (1948-55)")
N("pill", T, 1960.4, "Oral contraceptive.",
  [("contracept", "synthetic_drugs")], {"oral_contraceptive": True}, name="Birth-control pill (1960)")
N("silentspring", T, 1962.7, "Pesticides poison wildlife and people.",
  [("document_harm", "synthetic_pesticides")], {"environmental_harm_visible": True}, name="Silent Spring (1962)")
N("arpanet", T, 1969.8, "Packet-switched military research network.",
  [("network_computers", "computing_era & containment_required")], {"networked_computing": True}, name="ARPANET (1969)")
N("glyphosate", T, 1974.2, "Broad-spectrum herbicide.",
  [("kill_weeds", "petrochemicals & synthetic_pesticides")], {"glyphosate_in_use": True}, name="Glyphosate herbicide (1974)")
N("pc", T, 1981.6, "Personal computers.",
  [("compute_personally", "computing_era")], {"personal_computing": True}, name="Personal computer (1981)")
N("ultraprocessed", T, 1985.0, "Ultra-processed food industry.",
  [("process_food", "industrial_agriculture & chemical_in_food_supply")], {"chronic_disease_rising": (True, None, 1995)}, name="Ultra-processed food industry (1980s)")
N("climate_sci", T, 1988.48, "Global warming is real and human-caused (Hansen testimony).",
  [("warming_documented", "oil_economy & computing_era")], {"climate_science_consensus": True}, name="Climate science reaches Congress (1988)")
N("www", T, 1991.6, "The World Wide Web.",
  [("publish_web", "networked_computing & personal_computing")], {"internet": True}, name="World Wide Web (1991)")
N("rrcrops", T, 1996.3, "Crops engineered to tolerate glyphosate.",
  [("engineer_crops", "glyphosate_in_use & industrial_agriculture")], {"agricultural_chemical_dependency": True}, name="Roundup Ready GM crops (1996)")
N("oxycontin", T, 1996.0, "Long-acting opioid painkiller.",
  [("market_opioids", "synthetic_drugs")], {"opioid_crisis": (True, None, 2000)}, name="OxyContin (1996)")
N("socialmedia", T, 2004.1, "Social networks.",
  [("connect_everyone", "internet")], {"social_media": True, "big_tech_power": (True, None, 2012)}, name="Social media (2004)")
N("iphone", T, 2007.5, "Smartphone.",
  [("mobile_computing", "internet & social_media")],
  {"smartphones": True, "manufacturer_lockin": True, "mental_health_crisis_youth": (True, None, 2015)}, name="Smartphone (2007)")
N("bitcoin", T, 2009.0, "Money without banks or central banks (the genesis block cites a bank bailout headline).",
  [("money_without_banks", "internet & bank_bailouts")], {"crypto_alt_money": True}, name="Bitcoin (2009)")
N("fentanyl", T, 2013.5, "Illicit synthetic fentanyl floods drug markets.",
  [("synthetic_opioid_wave", "opioid_crisis & drug_war")], {"fentanyl_deaths": True}, name="Illicit fentanyl wave (2013)")
N("covid", T, 2020.2, "Pandemic and biomedical response: mRNA vaccines and mandates.",
  [("pandemic_response", "synthetic_drugs & internet")],
  {"pandemic": (True, 2), "unemployment_high": (True, 1.5), "mrna_vaccines": (True, None, 2020.95),
   "government_mandate_on_body": (True, 1.2, 2021.7), "distrust_of_health_agencies": (True, None, 2021.7)}, name="COVID-19 pandemic and mRNA vaccines (2020)")
N("glp1", T, 2021.45, "GLP-1 drugs for obesity.",
  [("treat_obesity", "synthetic_drugs & chronic_disease_rising")], {"glp1_drugs": True}, name="GLP-1 obesity drugs (2021)")
N("llm", T, 2022.9, "Large language models.",
  [("generative_ai", "internet & big_tech_power & computing_era")],
  {"ai_capability_frontier": True, "tech_displaces_jobs": (True, None, 2024), "energy_demand_surge": (True, None, 2024)}, name="Large language models (ChatGPT, 2022)")

# ============================== PREDICTIONS (analyst judgment, not model output) ==============================
PREDICTIONS = [
    dict(id="p_war_cartels", web=W, year=2027.5, horizon="by end of 2027", p=0.40,
         name="Sustained US military campaign against designated cartels, including land strikes",
         tenet="Cartels are narco-terrorists at war with America; the war-on-terror toolkit applies to them.",
         rules=[("land_war_on_cartels", "cartels_designated_terrorist & force_against_cartels & fentanyl_deaths & border_crisis_claim")],
         effects={"war_on_terror": True},
         why="The terrorism framework (1972 UN, 1996 AEDPA, 2001 AUMF) has now been extended to cartels, and maritime strikes began in 2025. Each prior extension of the framework was followed by wider use of force.",
         falsify="Mexico and other host states agree to joint operations that replace US strikes, or Congress restricts the use of force."),
    dict(id="p_war_taiwan", web=W, year=2029.5, horizon="by 2030", p=0.10,
         name="Taiwan Strait blockade or quarantine crisis with US naval involvement",
         tenet="Chip supply and the dollar order depend on deterring China around Taiwan.",
         rules=[("deter_china_taiwan", "great_power_rivalry_china & ai_chip_dependency & dollar_reserve_challenged")],
         effects={"oil_supply_threatened": True, "inflation_high": True},
         why="Every premise is true today: rivalry, chip dependence and an openly challenged dollar. The low probability reflects strong mutual deterrence, not missing logic.",
         falsify="Onshoring of leading-edge chips cuts dependence, or a US-China settlement lowers the rivalry."),
    dict(id="p_soc_ai_labor", web=S, year=2027.3, horizon="by 2028", p=0.55,
         name="AI job-displacement labor movement (white-collar organizing, 'human-made' rules, robot-tax demands)",
         tenet="Work done by AI must not strip workers of income and dignity; the gains must be shared.",
         rules=[("workers_need_protection_from_ai", "tech_displaces_jobs & ai_capability_frontier & !ai_regulation_federal")],
         effects={"labor_unrest": True},
         why="Same pattern as the Knights of Labor after factory industry: a technology displaces work, no law protects workers, and an organized movement follows.",
         falsify="AI raises employment in affected occupations, or federal law creates displacement protections first."),
    dict(id="p_soc_soundmoney", web=S, year=2027.0, horizon="by 2028", p=0.35,
         name="Multi-state sound-money movement (gold and silver legal tender, state bullion or bitcoin reserves)",
         tenet="Fiat debasement steals savings; states must restore hard money.",
         rules=[("money_must_be_hard", "fiat_dollar & debt_to_gdp_high & crypto_alt_money & state_is_coercion")],
         why="It recombines the Greenback-era money fight with libertarian anti-fiat logic and crypto. It is fed by the economic web: fiat dollar, high debt and stablecoin law.",
         falsify="Inflation stays near 2% and interest costs fall, removing the debasement premise."),
    dict(id="p_soc_maha_split", web=S, year=2026.9, horizon="by 2027", p=0.50,
         name="MAHA splinter: state pesticide-labeling and glyphosate litigation campaign",
         tenet="If Washington will not restrict glyphosate, states, juries and labels will.",
         rules=[("route_around_federal_block", "food_system_is_harmful & agricultural_chemical_dependency & !glyphosate_must_be_restricted")],
         why="The MAHA rule 'restrict glyphosate' is blocked by the exception 'agriculture depends on glyphosate-tolerant crops'. Blocked movements historically reroute to states and courts, as temperance did before national Prohibition.",
         falsify="Federal restrictions pass, which would remove the block, or farm-state opposition captures the splinter."),
    dict(id="p_econ_fiscal_dom", web=E, year=2029.0, horizon="by 2030", p=0.20,
         name="Fiscal dominance: Fed caps long-term yields or formally coordinates with Treasury on debt costs",
         tenet="When debt service threatens the state, keeping the dollar system stable requires capping rates.",
         rules=[("cap_yields", "debt_to_gdp_high & interest_cost_high & dollar_stability_priority", "inflation_high")],
         effects={"credit_directed_by_central_bank": True},
         why="This repeats the 1942 yield peg, the window-guidance-style precedent. The unless-clause matters: high inflation blocks it, as it ended the peg in 1951.",
         falsify="Interest costs fall, or inflation stays high, which keeps the exception active."),
    dict(id="p_econ_cbdc_ban", web=E, year=2027.0, horizon="by 2027", p=0.45,
         name="Statutory ban on a Fed retail CBDC, leaving regulated stablecoins as the digital dollar",
         tenet="Digital money must not become a surveillance tool; private dollar stablecoins extend dollar reach instead.",
         rules=[("ban_retail_cbdc", "stablecoin_framework & instant_digital_money & surveillance_revealed & state_is_coercion")],
         why="Every premise is true after the GENIUS Act. Dollar-stability logic favors private stablecoins backed by T-bills over a Fed retail CBDC.",
         falsify="A major stablecoin failure shifts opinion toward a public digital dollar."),
    dict(id="p_tech_agents", web=T, year=2028.0, horizon="by 2028", p=0.50,
         name="Agentic AI automates a large share of routine white-collar tasks",
         tenet="Software agents complete multi-step work, not just answer questions.",
         rules=[("deploy_agents", "ai_capability_frontier & energy_demand_surge & instant_digital_money")],
         effects={"tech_displaces_jobs": True},
         why="Frontier models, data-center buildout and instant payment rails are all in place. This prediction feeds the predicted AI labor movement.",
         falsify="Reliability limits keep agents in pilot use, or energy constraints cap deployment."),
    dict(id="p_tech_humanoid", web=T, year=2030.0, horizon="by 2030", p=0.30,
         name="General-purpose humanoid robots deployed at scale in warehouses and factories",
         tenet="AI-driven robots do physical labor in human-built spaces.",
         rules=[("deploy_humanoids", "ai_capability_frontier & great_power_rivalry_china & tech_displaces_jobs")],
         effects={"tech_displaces_jobs": True},
         why="China rivalry drives industrial policy for robotics, and AI makes general-purpose control possible, as the reaper and assembly line did for earlier displacement waves.",
         falsify="Unit costs stay above human labor, or safety rules restrict deployment."),
]
