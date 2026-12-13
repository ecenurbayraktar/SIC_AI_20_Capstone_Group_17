"""Fixed Turkish templates, one per category (card guidelines, section 4).

A template carries no detail of its own: the opener invites the caregiver to share the
source memory, which the app shows next to the card, and the question asks about a feeling.
"""

from __future__ import annotations

from backend.cards.drafts import CardDraft

TEMPLATES: dict[str, tuple[str, str]] = {
    "FAMILY": ("{address}, ailenizle ilgili güzel bir anınızı sizinle paylaşmak istiyorum.",
               "Ailenizle bir arada olmak size nasıl hissettirirdi?"),
    "CAREER": ("{address}, çalıştığınız yıllardan bir anınızı sizinle paylaşmak istiyorum.",
               "İşinizin en çok hangi yanı hoşunuza giderdi?"),
    "HOBBY": ("{address}, sevdiğiniz bir uğraşla ilgili bir anınızı sizinle paylaşmak istiyorum.",
              "Bu uğraşla vakit geçirmek size iyi gelir miydi?"),
    "TRAVEL": ("{address}, bir yolculuğunuzla ilgili bir anınızı sizinle paylaşmak istiyorum.",
               "Yola çıkmak size heyecan verir miydi?"),
    "FOOD": ("{address}, sofranızla ilgili güzel bir anınızı sizinle paylaşmak istiyorum.",
             "Bu yemek size sıcak bir his veriyor mu?"),
    "OTHER": ("{address}, güzel bir anınızı sizinle paylaşmak istiyorum.",
              "Bunu dinlemek size nasıl geliyor?"),
}


def template_card(category: str, address: str, source_ids: list[int]) -> CardDraft:
    opener, question = TEMPLATES[category]
    return CardDraft(opener=opener.format(address=address), question=question, source_ids=list(source_ids))
