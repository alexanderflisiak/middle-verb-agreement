"""Words of the main study. None of them occurs in Gray's (2026) lexicon.

Nouns are person nouns with a regular plural. Verbs are transitive, take a person as subject and
object, and both present forms are a single token in all eight models (checked by check_tokens.py).
"""

NOUNS = """
accountant actor actress adviser agent ambassador analyst anchor apprentice architect archivist
artist astronaut athlete attendant auditor baker banker barber bartender biologist blacksmith
boxer broker builder butcher butler captain carpenter cashier chef chemist chief cleaner clerk
client coach colonel comedian commander composer consultant contractor cook coordinator counselor
courier cousin critic curator customer cyclist dancer dealer dean delegate dentist deputy
designer developer dietitian diplomat director doorman drummer driver economist electrician
emperor engineer examiner executive explorer farmer firefighter fisherman florist forester
gardener general geologist goalkeeper golfer governor grocer guard guest guide guitarist gymnast
hairdresser historian hunter illustrator inventor investor janitor jeweler jockey jogger juror
keeper king knight landlord librarian lifeguard linguist locksmith magician maid mason mayor
merchant messenger midwife miner minister model monk musician neighbor novelist nun officer
official operator optician organizer owner painter paramedic partner passenger pastor patient
pharmacist philosopher photographer physician physicist pianist planner plumber poet politician
porter postman potter preacher president priest prince princess principal prisoner producer
professor programmer promoter prosecutor psychologist publisher pupil queen rabbi ranger realtor
receptionist referee researcher resident retailer rider runner sailor salesman scholar sculptor
secretary sergeant servant settler shepherd sheriff singer skater soldier speaker sponsor
steward striker supervisor supplier surgeon surveyor swimmer tailor technician tenant therapist
trader trainer translator traveler treasurer tutor umpire undertaker vendor veteran violinist
visitor waiter waitress warden weaver welder winner witness wizard worker wrestler writer
""".split()[:200]

# verb: past tense (used for V3)
VERBS = {
    "like": "liked", "know": "knew", "see": "saw", "meet": "met", "call": "called",
    "help": "helped", "visit": "visited", "trust": "trusted", "thank": "thanked",
    "watch": "watched", "hear": "heard", "find": "found", "love": "loved", "hate": "hated",
    "need": "needed", "pick": "picked", "push": "pushed", "pull": "pulled", "hold": "held",
    "serve": "served", "teach": "taught", "lead": "led", "pay": "paid", "ask": "asked",
    "fire": "fired", "warn": "warned", "save": "saved", "avoid": "avoided", "phone": "phoned",
    "email": "emailed", "kiss": "kissed", "kick": "kicked", "fear": "feared",
    "respect": "respected", "miss": "missed", "remember": "remembered", "believe": "believed",
    "understand": "understood", "mention": "mentioned", "describe": "described",
    "treat": "treated", "interview": "interviewed", "examine": "examined",
    "challenge": "challenged", "surprise": "surprised", "date": "dated", "employ": "employed",
    "train": "trained", "coach": "coached", "guide": "guided", "inform": "informed",
    "contact": "contacted", "recognize": "recognized", "identify": "identified",
    "choose": "chose", "select": "selected", "recommend": "recommended",
    "encourage": "encouraged", "recruit": "recruited", "report": "reported",
    "arrest": "arrested", "capture": "captured",
}

ADVERBIALS = ["almost certainly still", "quite probably also", "very likely still",
              "more often than not"]


def plural(noun):
    irregular = {"fisherman": "fishermen", "doorman": "doormen", "postman": "postmen",
                 "salesman": "salesmen", "midwife": "midwives"}
    if noun in irregular:
        return irregular[noun]
    if noun.endswith(("s", "ss", "ch", "sh", "x")):
        return noun + "es"
    if noun.endswith("y") and noun[-2] not in "aeiou":
        return noun[:-1] + "ies"
    return noun + "s"


def third_person(verb):
    if verb.endswith(("s", "ch", "sh", "x", "o")):
        return verb + "es"
    if verb.endswith("y") and verb[-2] not in "aeiou":
        return verb[:-1] + "ies"
    return verb + "s"
