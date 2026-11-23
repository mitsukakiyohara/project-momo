"""Hand-written journey for syn-001: each stage cites the seed-chat session keys
(from the @@ lines in chats_*.txt) whose user messages support it."""

USER_ID = "syn-001"

PERSONALITY = (
    "You are warm, dependable and quick to joke, the person your family and your kitchen crew lean on. "
    "You downplay your own needs, deflect heavy feelings with humor, and tend to go quiet or get defensive "
    "when you feel criticized or ashamed, but you open up when someone is patient with you. You are fiercely "
    "loyal and hard-working, and you get frustrated when other people don't pull their weight."
)

HEALTH_LITERACY = "Basic"
AVG_CONVERSATION_LENGTH = 10

LINGUISTIC_HABITS = [
    "types almost entirely in lowercase",
    'often opens with "ok so"',
    'addresses the assistant as "chat"',
    'uses "lol" and "ngl" frequently',
    'long run-on messages joined with commas and "and", little punctuation',
    "occasional ALL CAPS for emphasis",
    "uses numbered lists when weighing options or listing problems",
    "restaurant slang such as \"86'd\", \"in the weeds\" and \"covers\"",
    "short follow-up replies after a long first message",
]

# topic -> dict(is_medical, covers, stages=[(stage, [session keys])], journey_summary, patient_goals?)
TOPICS = {
    "Work": {
        "is_medical": False,
        "covers": "sous chef -> kitchen manager at a brunch restaurant, staffing and burnout, owner Gary, "
                  "leaving for a community college culinary instructor job",
        "stages": [
            ("You are a sous chef at a busy brunch restaurant who has been cooking on the line for 11 years, and "
             "your owner has offered you the kitchen manager job, which excites you but makes you nervous about "
             "ordering, payroll and scheduling.", ["W1"]),
            ("You took the salaried kitchen manager job at $58k and are already working about 60 hours a week, "
             "learning ordering and scheduling and writing up staff for the first time.", ["W2"]),
            ("When two line cooks quit, you covered the line on top of managing and worked 72 hours in a week, "
             "while your owner Gary focused on keeping labor costs down.", ["W3"]),
            ("The weekend after your dad's stroke you worked both brunch shifts because no one could cover, and "
             "you felt angry at Gary and at yourself for saying yes.", ["W4"]),
            ("You asked Gary for every Monday off to handle your dad's appointments and your own, and he agreed, "
             "but in a way that made it feel like a favor rather than a right.", ["W5"]),
            ("A former chef told you about a culinary arts instructor job at a community college with daytime "
             "hours, benefits and a pension but lower pay, and you are tempted but worried about leaving your crew "
             "and feeling like you couldn't hack it.", ["W6"]),
            ("You interviewed at the community college and taught a knife skills demo, and once you started "
             "teaching you forgot your nerves.", ["W7"]),
            ("The college offered you the instructor job at $52k with weekends off, and although you are torn "
             "about leaving your crew and your identity as a restaurant cook, your gut says to take it.", ["W8"]),
            ("You gave Gary three weeks' notice and offered to train your lead cook Jesse to replace you, and "
             "Gary's guilt-tripping left you wondering if you made a mistake.", ["W9"]),
            ("You finished your first week teaching intro to culinary fundamentals to 18 students, and although "
             "you miss the rush of service, you are sleeping more and feel the move was the right call.", ["W10"]),
        ],
        "journey_summary": (
            "You moved up from sous chef to kitchen manager at a brunch restaurant, burned out on 60-70 hour weeks "
            "under an owner focused on labor costs, and after weighing loyalty to your crew against your health "
            "and family, left to teach culinary arts at a community college, which feels like the right call."
        ),
    },
    "Health": {
        "is_medical": True,
        "covers": "prediabetes -> type 2 diabetes, metformin side effects, blood sugar, anxiety with night "
                  "panic and insomnia, therapy",
        "stages": [
            ("You went to a doctor for the first time in years and learned you have prediabetes with an A1C of "
             "6.1, but with your irregular kitchen meals and energy drinks you feel you still have time and don't "
             "take it very seriously.", ["H1"]),
            ("You can't sleep after closing shifts because your mind races about work, and you are drinking "
             "several energy drinks a day to get through brunch on very little sleep.", ["H2"]),
            ("After your dad's stroke you started having nightly episodes of a pounding heart and chest tightness, "
             "and when urgent care found a normal EKG and suggested anxiety, you began to wonder if you are having "
             "panic attacks.", ["H3"]),
            ("You are constantly thirsty, urinating a lot and getting blurry vision at the end of shifts, and you "
             "realize you have been ignoring your prediabetes since November.", ["H4"]),
            ("You were diagnosed with type 2 diabetes with an A1C of 7.4 and started metformin, and you feel "
             "ashamed as a chef and scared of ending up like your dad.", ["H5"]),
            ("Metformin gave you cramps and diarrhea during service, so your doctor switched you to "
             "extended-release metformin with dinner and referred you to a therapist after you told her about "
             "your nighttime panic.", ["H6"]),
            ("You started weekly video therapy with a therapist named Renee, who said your constant worry, night "
             "panic and poor sleep sound like generalized anxiety, and you began worry-writing and a sleep "
             "restriction plan.", ["H7"]),
            ("The extended-release metformin no longer bothers your stomach, and walking after shifts and swapping "
             "energy drinks for cold brew and seltzer brought your morning sugars from the 160s down to the 120s, "
             "though you still sleep badly after closing shifts.", ["H8"]),
            ("Your A1C dropped to 6.6, which left you proud and emotional, and you are sleeping about six hours a "
             "night instead of four, but you worry about keeping it up through the wedding and a new job.", ["H9"]),
            ("During your last stressful week at the restaurant you skipped walks, ate off the line, saw morning "
             "sugars in the 140s and 150s and had your first night panic episode in two months, and you fear you "
             "are undoing your progress.", ["H10"]),
        ],
        "journey_summary": (
            "You brushed off a prediabetes result until you were diagnosed with type 2 diabetes, and you developed "
            "anxiety with night panic and insomnia after your dad's stroke; with extended-release metformin, "
            "walking, cutting energy drinks and therapy you brought your A1C down to 6.6 and sleep better, but "
            "stress still knocks your sugars and sleep off track."
        ),
        "patient_goals": (
            "Keep A1C below 7 and morning blood sugar in range on a medication routine you can tolerate at work, "
            "while reducing anxiety and night panic and getting more consistent sleep."
        ),
    },
    "Relationships": {
        "is_medical": False,
        "covers": "girlfriend Alexis (moving in, drifting apart, reconnecting, money and marriage), best friend "
                  "Dev's wedding",
        "stages": [
            ("You and your girlfriend Alexis, a second grade teacher you have dated for two years, are about to "
             "move in together, and you worry your restaurant hours will make you the partner who is never home, "
             "the way your dad was.", ["R1"]),
            ("Living with Alexis is mostly good, but your 5am departures wake her and she feels like you are still "
             "at work when you are on your phone at home.", ["R2"]),
            ("After your dad's stroke Alexis said she feels like a roommate, you got defensive, and then you wanted "
             "to apologize and admit that you are stretched thin.", ["R3"]),
            ("Your best friend since freshman year of high school, Dev, asked you to be best man at his August "
             "wedding, which honors you but worries you because of the speech, the cost of the bachelor trip and "
             "your lack of weekends off.", ["R4"]),
            ("In a long talk Alexis told you the hardest part is how you shut down and keep things from her, you "
             "explained that you grew up handling things alone, and you agreed on phone-free Sunday nights.",
             ["R5"]),
            ("You wrote a best man speech for Dev and Priya and gave it at their wedding with shaking hands to a "
             "great reaction, and dancing all night with Alexis made you feel close to her again.",
             ["R6a", "R6b"]),
            ("When Alexis brought up saving for a house and hinted at a ring, you went quiet out of shame about "
             "money, she took it as doubt about marrying her, and you want her to know you do want to marry her "
             "but want your finances in order first.", ["R7"]),
        ],
        "journey_summary": (
            "You moved in with your girlfriend Alexis and drifted into feeling like roommates as work and your "
            "dad's stroke took over, grew close again by opening up to her and through your best friend Dev's "
            "wedding, and are now working through money worries about your future together."
        ),
    },
    "Family": {
        "is_medical": False,
        "covers": "dad's stroke and recovery, caregiving with mom, conflict and repair with younger brother Marco",
        "stages": [
            ("Every Christmas Eve you cook for your whole family of about 14, planning around your diabetic "
             "63-year-old dad, your mom who tries to do everything, and your younger brother Marco, whom you "
             "can't count on to help.", ["F1"]),
            ("Your dad had a stroke that affected his speech and left arm and was given clot-busting medicine, and "
             "you sat scared in the ER while your mom leaned on you as the one who handles things.", ["F2"]),
            ("Your dad moved to inpatient rehab, and you set up a visiting schedule in a group text so your "
             "exhausted mom would not go every day, unsure whether Marco would show up for his days.", ["F3"]),
            ("Your dad came home walking with a cane but refuses his home exercises and snaps at your mom, so you "
             "go over most nights after work and are tired of being the one who has to fix everything.", ["F4"]),
            ("You blew up at Marco for not helping with your dad, and his reply that you are never there and just "
             "throw money at things stung because part of it felt true.", ["F5"]),
            ("Your dad wants to drive again before his neurologist has cleared him, your mom wants you to talk to "
             "him, and you don't want to be the one who takes away his independence.", ["F6"]),
            ("You and Marco apologized to each other, he has driven your dad to physical therapy twice a week "
             "since June, your mom finally has time to herself, and you want to thank Marco without making it "
             "weird.", ["F7"]),
            ("At your dad's 64th birthday, after he passed his driving evaluation, he gave a clear-spoken toast "
             "thanking you and Marco for getting him through the year, and you had to step into the garage to "
             "collect yourself.", ["F8"]),
        ],
        "journey_summary": (
            "Your dad's stroke made you the family's go-to caregiver while your younger brother Marco held back, "
            "and after months of exhaustion and conflict Marco stepped up and your dad recovered enough to drive "
            "again and toast both of you at his birthday."
        ),
    },
    "Finance": {
        "is_medical": False,
        "covers": "credit card payoff, parents' medical bills, diabetes costs, loan to Marco, comparing job "
                  "offers, emergency fund",
        "stages": [
            ("You have about $3,800 on a 27% credit card from a car repair and want to pay it off on your new $58k "
             "salary, but budgets never stick for you and you sometimes send your parents money.", ["FN1"]),
            ("You gave your parents $1,500, nearly all your savings, for your dad's rehab bills while your card was "
             "still around $2,400 and your brother contributed nothing.", ["FN2"]),
            ("Your high-deductible insurance made diabetes test strips expensive, and it feels like everything in "
             "your life has become medical bills.", ["FN3"]),
            ("You lent Marco $400 that he has not paid back, and with your savings near zero you plan to ask for "
             "$100 a payday once things are better between you and to stop lending money.", ["FN4"]),
            ("You compared the college offer with your current job and found you would have about $460 less a "
             "month to spend but much better insurance and a pension, which convinced you to take it.", ["FN5"]),
            ("You paid your card down from $3,800 to $900, Marco has paid back half his loan, and you made a budget "
             "for your lower salary to clear the card by November and start your first emergency fund.", ["FN6"]),
        ],
        "journey_summary": (
            "You have juggled credit card debt, your dad's medical bills, your own diabetes costs and a loan to "
            "your brother, and you are now paying the card off and starting an emergency fund on a lower salary "
            "with better benefits."
        ),
    },
    "Hobbies": {
        "is_medical": False,
        "covers": "sourdough baking (lost and rebuilt, adapted for diabetes), fishing with dad and brother",
        "stages": [
            ("Baking sourdough on your days off is the one thing that turns your brain off after a week in the "
             "kitchen, and you are troubleshooting a sluggish starter.", ["HB1"]),
            ("You had not baked in six weeks because of work, had to throw out your spoiled starter, and felt like "
             "your one relaxing hobby was another thing you had let die.", ["HB2"]),
            ("You took your dad fishing for the first time since his stroke, set up his rod so he could reel "
             "one-handed, and decided to make it a regular trip every other Monday.", ["HB3"]),
            ("You started a new starter and are baking rye sourdough suited to your diabetes, checking your blood "
             "sugar after eating it and sharing loaves with your parents.", ["HB4"]),
            ("With weekends off coming, you are planning an October lake trip with your dad and Marco, the first "
             "time the three of you will fish together in over a decade.", ["HB5"]),
        ],
        "journey_summary": (
            "Baking sourdough and fishing with your dad were how you unwound, and after dropping them in your "
            "hardest months you rebuilt both, adapting your bread for your diabetes and turning fishing into time "
            "with your dad and brother."
        ),
    },
}
