"""Automatic checks a drafted card must pass before the caregiver sees it (card guidelines, section 4).

Rejections send the request to the fixed template; flags keep the card but mark it for review.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from backend.cards.drafts import CardDraft
from backend.eligibility import ineligibility_reasons, matches_topic
from ml.text import normalize_memory_text

RECALL_PHRASES = ("hatırlı", "hatırla", "unuttu", "bilin bakalım", "kim olduğumu")
# Principle 6: no medical or therapeutic language, and so no diagnosis or treatment claims.
# A term the cited sources use themselves (a pharmacist's working life) is allowed.
MEDICAL_TERMS = ("teşhis", "tanı koy", "tedavi", "terapi", "terapö", "ilaç", "demans", "alzheimer", "bunama",
                 "hafıza egzersiz", "beyin egzersiz", "hastalığınız")
# Cards address the person as "siz", like the templates; "sen" pronouns mix the two forms.
INFORMAL_PRONOUNS = frozenset({"sen", "sana", "seni", "senin", "senden", "sende", "seninle", "sence"})
# Memories are written in the person's own voice ("atölyemde", "yapardık"). The caregiver reads the card
# to the person, so the card speaks about "you": first-person words are a copy of the source's voice.
FIRST_PERSON_PRONOUNS = frozenset({"ben", "benim", "bana", "beni", "benden", "bende", "benimle",
                                   "biz", "bizim", "bize", "bizi", "bizden", "bizde", "bizimle"})
# Past tense, first person: yapardım, gittik, sevmiştim, dinlenirdik. Such a verb has at least five
# letters (aldım, dedik), which leaves out short words such as "tik".
_FIRST_PERSON_PAST = re.compile(r"^\w{2,}[dt][ıiuü][mk]$")
# First person plural possessive, with any case ending: gençliğimizde, evimiz, yediğimiz.
_FIRST_PERSON_PLURAL_POSSESSIVE = re.compile(r"[ıiuü]?m[ıiuü]z([ıiuü]n|[ıiuü]|[ae]|[dt][ae]|[dt][ae]n|l[ae])?$")
# First person singular possessive followed by a case ending: atölyemde, annemin, oğlumla, oltamı.
# Bare forms ("annem") and these are also ordinary words ending in m, so they count only when the
# same word is in a cited source, which is where a copied voice comes from.
_FIRST_PERSON_POSSESSIVE_CASE = re.compile(r"m([ıiuü]n|[ıiuü]|[ae]|[dt][ae]|[dt][ae]n|l[ae])$")
FIRST_PERSON_EXCEPTIONS = frozenset({"artık", "yardım", "adım", "katık", "kütük", "tanıdık", "temiz", "semiz",
                                     "akşamı", "akşamda", "akşamın", "akşamla", "resimde", "resimden",
                                     "resmi", "isimle", "üzümle", "kilimde", "zamanla"})
OPENER_MAX_WORDS = 25
QUESTION_MAX_WORDS = 15

_SENTENCE_END = re.compile(r"(?<=[.!?…:;])\s+")
_TOKEN = re.compile(r"[\w'’]+")
_APOSTROPHE = re.compile(r"['’]")
_DIGITS = re.compile(r"\d+")


@dataclass
class CheckResult:
    rejections: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)


def _detail_tokens(text: str, *, skip_sentence_start: bool) -> list[str]:
    """Capitalized words and numbers, the details that must come from the sources.

    A capitalized word that only opens a sentence is skipped, unless it carries a suffix
    after an apostrophe ("Bursa'da"), which marks a proper name in Turkish.
    """
    details = []
    for sentence in _SENTENCE_END.split(text):
        for position, token in enumerate(_TOKEN.findall(sentence)):
            if _DIGITS.search(token):
                details.append(token)
            elif token[0].isupper():
                if skip_sentence_start and position == 0 and not _APOSTROPHE.search(token):
                    continue
                details.append(token)
    return details


def _unsupported(draft: CardDraft, sources: Sequence[Mapping[str, Any]], address: str) -> bool:
    source_text = " ".join(source["memory_text"] for source in sources)
    source_numbers = set(_DIGITS.findall(source_text))
    address_words = set(normalize_memory_text(address).split())
    tokens = (_detail_tokens(draft.opener, skip_sentence_start=True)
              + _detail_tokens(draft.question, skip_sentence_start=True)
              + [t for choice in draft.choices for t in _detail_tokens(choice, skip_sentence_start=False)])
    for token in tokens:
        numbers = _DIGITS.findall(token)
        if numbers:
            if not set(numbers) <= source_numbers:
                return True
            continue
        stem = _APOSTROPHE.split(token)[0]
        if normalize_memory_text(stem) in address_words:
            continue
        if not matches_topic(source_text, stem):
            return True
    return False


def _words(text: str) -> list[str]:
    return [_APOSTROPHE.split(token)[0] for token in _TOKEN.findall(normalize_memory_text(text))]


def _first_person(draft: CardDraft, sources: Sequence[Mapping[str, Any]]) -> bool:
    source_words = set(_words(" ".join(source["memory_text"] for source in sources)))
    for word in _words(" ".join(draft.texts())):
        if word in FIRST_PERSON_EXCEPTIONS:
            continue
        if word in FIRST_PERSON_PRONOUNS or _FIRST_PERSON_PAST.search(word):
            return True
        if _FIRST_PERSON_PLURAL_POSSESSIVE.search(word):
            return True
        if word in source_words and _FIRST_PERSON_POSSESSIVE_CASE.search(word):
            return True
    return False


def check_card(draft: CardDraft, sources: Sequence[Mapping[str, Any]], *, profile_id: int,
               excluded_topics: Sequence[str], address: str) -> CheckResult:
    """Check a draft against the memories offered to it. `sources` are memory dicts as the API returns them."""
    result = CheckResult()
    by_id = {source["id"]: source for source in sources}
    text = normalize_memory_text(" ".join(draft.texts()))

    if any(phrase in text for phrase in RECALL_PHRASES):
        result.rejections.append("recall_phrase")
    if INFORMAL_PRONOUNS & set(_words(" ".join(draft.texts()))):
        result.rejections.append("informal_address")
    if any(matches_topic(text, topic) for topic in excluded_topics):
        result.rejections.append("excluded_topic")

    if not draft.source_ids or any(source_id not in by_id for source_id in draft.source_ids):
        result.rejections.append("unknown_source")
    cited = [by_id[source_id] for source_id in draft.source_ids if source_id in by_id]
    if any(source["profile_id"] != profile_id or ineligibility_reasons(source, excluded_topics)
           for source in cited):
        result.rejections.append("ineligible_source")
    cited_text = " ".join(source["memory_text"] for source in cited)
    if any(matches_topic(text, term) and not matches_topic(cited_text, term) for term in MEDICAL_TERMS):
        result.rejections.append("medical_language")
    if cited and _unsupported(draft, cited, address):
        result.rejections.append("unsupported_detail")
    if _first_person(draft, cited):
        result.rejections.append("first_person")

    question_marks = draft.opener.count("?") + draft.question.count("?")
    if "?" not in draft.question:
        result.flags.append("no_question")
    if question_marks > 1:
        result.flags.append("multiple_questions")
    if len(draft.opener.split()) > OPENER_MAX_WORDS:
        result.flags.append("opener_too_long")
    if len(draft.question.split()) > QUESTION_MAX_WORDS:
        result.flags.append("question_too_long")
    if draft.choices and len(draft.choices) != 2:
        result.flags.append("choices_not_two")
    return result
