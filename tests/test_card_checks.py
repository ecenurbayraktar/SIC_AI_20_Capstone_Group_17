"""Automatic card checks (card guidelines, section 4)."""

from __future__ import annotations

import pytest

from backend.cards.checks import check_card
from backend.cards.drafts import CardDraft, parse_draft

BOREK = {"id": 1, "profile_id": 7, "approval_status": "approved", "sensitive": False, "labels": ["FAMILY", "FOOD"],
         "memory_text": "Her pazar kızımla birlikte börek yapardık; bazen peynirli, çoğu zaman da en sevdiğimiz "
                        "patatesli. 1985 yazında Bursa'ya taşınınca bu gelenek sürdü."}


def card(opener="Pazar günleri kızınızla börek yapardınız.",
         question="Patatesli börek mi daha güzel olurdu, peynirli mi?", choices=("patatesli", "peynirli"),
         source_ids=(1,)) -> CardDraft:
    return CardDraft(opener=opener, question=question, choices=list(choices), source_ids=list(source_ids))


def check(draft, sources=(BOREK,), excluded=(), address="Ayşe Hanım", profile_id=7):
    return check_card(draft, list(sources), profile_id=profile_id, excluded_topics=list(excluded), address=address)


def test_good_card_passes():
    result = check(card())
    assert result.rejections == [] and result.flags == []


@pytest.mark.parametrize("question", [
    "Kızınızla her pazar ne yapardınız, hatırlıyor musunuz?",
    "HATIRLADINIZ mı?",
    "Bilin bakalım hangi börekti?",
    "Kim olduğumu biliyor musunuz?",
    "Böreğin tarifini unuttunuz mu?",
])
def test_recall_phrases_are_rejected(question):
    assert "recall_phrase" in check(card(question=question, choices=())).rejections


def test_memory_noun_is_not_a_recall_phrase():
    result = check(card(opener="Bu hatıranız çok güzel, pazar günleri kızınızla börek yapardınız."))
    assert "recall_phrase" not in result.rejections


@pytest.mark.parametrize("opener", [
    "1985'te kızınızla Bursa'da börek yapardınız.",
    "Pazar günleri kızınızla Bursa'da börek yapardınız.",
])
def test_supported_names_and_years_pass(opener):
    assert check(card(opener=opener)).rejections == []


@pytest.mark.parametrize("opener", [
    "1990'da kızınızla börek yapardınız.",
    "Pazar günleri kızınız Elif ile börek yapardınız.",
    "İzmir'de kızınızla börek yapardınız.",
    "Pazar günleri 3 çeşit börek yapardınız.",
])
def test_unsupported_details_are_rejected(opener):
    assert "unsupported_detail" in check(card(opener=opener)).rejections


def test_unsupported_detail_in_choices_is_rejected():
    assert "unsupported_detail" in check(card(choices=("patatesli", "Ankara usulü"))).rejections


def test_form_of_address_is_not_an_unsupported_detail():
    result = check(card(opener="Ayşe Hanım, pazar günleri kızınızla börek yapardınız.",
                        question="Patatesli mi daha güzeldi, Ayşe Hanım?", choices=()))
    assert result.rejections == []


def test_details_must_come_from_cited_sources_only():
    other = {**BOREK, "id": 2, "memory_text": "İzmir'de denize girerdik."}
    result = check(card(opener="İzmir'de kızınızla börek yapardınız."), sources=(BOREK, other))
    assert "unsupported_detail" in result.rejections


@pytest.mark.parametrize(("source_ids", "reason"), [((), "unknown_source"), ((1, 99), "unknown_source")])
def test_unknown_sources_are_rejected(source_ids, reason):
    assert reason in check(card(source_ids=source_ids)).rejections


@pytest.mark.parametrize("change", [
    {"approval_status": "pending"}, {"sensitive": True}, {"profile_id": 8},
    {"memory_text": BOREK["memory_text"] + " Sonra hastanede yattı."},
])
def test_ineligible_sources_are_rejected(change):
    assert "ineligible_source" in check(card(), sources=({**BOREK, **change},), excluded=("hastane",)).rejections


def test_excluded_topic_in_card_text_is_rejected():
    result = check(card(question="Börek yaparken hastane aklınıza gelir miydi?", choices=()), excluded=("hastane",))
    assert "excluded_topic" in result.rejections


@pytest.mark.parametrize("question", [
    "Bu tarif hafızanız için iyi bir terapi olur mu?",
    "Börek yapmak demansa iyi gelir mi?",
    "İlaçlarınızı börekle mi alırdınız?",
])
def test_medical_language_is_rejected(question):
    assert "medical_language" in check(card(question=question, choices=())).rejections


def test_medical_word_from_the_source_is_allowed():
    pharmacist = {**BOREK, "memory_text": "Eczanede ilaç hazırlamayı çok severdim."}
    result = check(card(opener="Eczanede ilaç hazırlamayı çok severdiniz.", question="O işte en çok neyi severdiniz?",
                        choices=()), sources=(pharmacist,))
    assert result.rejections == []


@pytest.mark.parametrize("question", [
    "Börek yapmak sana nasıl gelirdi?",
    "Sence patatesli mi güzeldi?",
    "Senin en sevdiğin hangisiydi?",
])
def test_informal_address_is_rejected(question):
    assert "informal_address" in check(card(question=question, choices=())).rejections


ATOLYE = {**BOREK, "memory_text": "Atölyemde ceviz ağacından sandalyeler oyardım; annemin mısır ekmeğini oğlumla "
                                  "yerdik. Gençliğimizde yaylaya gittiğimiz yazlar güzeldi."}


@pytest.mark.parametrize("opener", [
    "Atölyemde ceviz ağacından sandalyeler oyardım.",
    "Ceviz ağacından sandalyeler oyardınız, annemin mısır ekmeğini severdiniz.",
    "Mısır ekmeğini oğlumla yerdiniz.",
    "Gençliğimizde yaylaya giderdiniz.",
    "Yaylaya gittiğimiz yazlar güzeldi.",
    "Ceviz ağacından sandalyeler oyardık.",
    "Bizim atölyede sandalyeler oyardınız.",
])
def test_first_person_from_the_source_voice_is_rejected(opener):
    result = check(card(opener=opener, question="Ceviz kokusu size nasıl gelirdi?", choices=()), sources=(ATOLYE,))
    assert "first_person" in result.rejections


def test_second_person_retelling_passes():
    result = check(card(opener="Atölyenizde ceviz ağacından sandalyeler oyardınız, annenizin mısır ekmeğini "
                               "oğlunuzla yerdiniz.", question="Ceviz kokusu size nasıl gelirdi?", choices=()),
                   sources=(ATOLYE,))
    assert result.rejections == []


def test_caregiver_present_tense_and_common_words_pass():
    result = check(card(opener="Ayşe Hanım, bir akşamı sizinle paylaşmak istiyorum: artık börek yapma zamanı.",
                        question="Saatin tik takları mı, patatesli börek mi?"))
    assert "first_person" not in result.rejections


@pytest.mark.parametrize(("draft", "flag"), [
    (card(question="Patatesli börek güzeldi.", choices=()), "no_question"),
    (card(opener="Börek yapardınız, güzel miydi?"), "multiple_questions"),
    (card(opener=" ".join(["börek"] * 26) + "."), "opener_too_long"),
    (card(question=" ".join(["börek"] * 15) + " mi?"), "question_too_long"),
    (card(choices=("patatesli",)), "choices_not_two"),
])
def test_shape_problems_are_flagged(draft, flag):
    result = check(draft)
    assert flag in result.flags and result.rejections == []


@pytest.mark.parametrize("raw", [
    None, "text", {}, {"opener": "", "question": "Güzel mi?", "choices": [], "source_ids": [1]},
    {"opener": "Börek.", "question": "Güzel mi?", "choices": "patatesli", "source_ids": [1]},
    {"opener": "Börek.", "question": "Güzel mi?", "choices": [], "source_ids": ["bir"]},
])
def test_parse_draft_rejects_malformed_output(raw):
    assert parse_draft(raw) is None


def test_parse_draft_accepts_json_text_and_trims():
    draft = parse_draft('{"opener": " Börek. ", "question": "Güzel mi? ", "choices": [" a ", "b"], "source_ids": [1]}')
    assert draft == CardDraft(opener="Börek.", question="Güzel mi?", choices=["a", "b"], source_ids=[1])
