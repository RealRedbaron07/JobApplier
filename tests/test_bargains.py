from cardsnipe.bargains import eligible, pick_product


def test_only_clear_single_cards_get_browser_price_checks():
    assert eligible("Pokemon Lugia VSTAR 139/195 Silver Tempest")
    assert eligible("Lugia VSTAR Silver Tempest")  # no number: only priced if name and set pick one card
    for title in ("Any Pokémon card", "PSA 10 Lugia VSTAR 139/195 Silver Tempest",
                  "Lugia VSTAR 139/195 Japanese Silver Tempest", "Lugia VSTAR 139/195 cosmos holo Silver Tempest",
                  "Lugia VSTAR 139/195 1st edition reverse holo Silver Tempest",
                  "Lugia VSTAR 139/195 211/195 Silver Tempest", "Lugia VSTAR 139/195 jumbo Silver Tempest",
                  ):
        assert not eligible(title)
    # Played and damaged copies are priced at their own condition, so they are checked too.
    assert eligible("Lugia VSTAR 139/195 Silver Tempest LP") and eligible("Lugia VSTAR 139/195 Silver Tempest damaged")


def test_product_requires_unique_name_number_and_set():
    title = "Pokemon Lugia VSTAR 139/195 Silver Tempest"
    exact = {"name": "Lugia VSTAR", "number": "#139/195", "set": "SWSH12: Silver Tempest", "price": 6.94}
    wrong = {**exact, "set": "Prize Pack Series Cards", "price": 26.49}
    assert pick_product([wrong, exact], title) == exact
    assert pick_product([exact, exact], title) is None
    assert pick_product([wrong], title) is None


def test_product_matches_without_set_in_title_and_searches_by_number():
    from cardsnipe.bargains import search_query
    title = "Pokemon Cards Miraidon 028/084 Holo"
    product = {"name": "Miraidon", "number": "#028/084", "set": "SV: Some Set", "price": 1.5}
    assert pick_product([product], title) == product
    assert search_query("Trade or Sell Pokemon Greninja BREAK 41/122 XY BREAKpoint Card") == "41/122"


def test_reprints_need_set_words_to_break_ties_and_suffixes_are_ignored():
    title = "Greninja BREAK 41/122 XY BREAKpoint"
    original = {"name": "Greninja BREAK", "number": "#41/122", "set": "XY - BREAKpoint", "price": 35.3}
    reprint = {"name": "Greninja BREAK", "number": "#41/122", "set": "ME: 30th Celebration Classic Collection", "price": 10}
    worlds = {"name": "Greninja BREAK - 2016 (Cody Walinski)", "number": "#41/122", "set": "World Championship Decks", "price": 10}
    assert pick_product([worlds, reprint, original], title) == original
    assert pick_product([reprint, original], "Greninja BREAK 41/122") is None


def test_leading_zeros_in_card_numbers_still_match():
    product = {"name": "Dodrio", "number": "#034/064", "set": "Jungle", "price": 4.8}
    assert pick_product([product], "Pokemon Jungle Dodrio 34/64 Trading Card") == product


def test_plain_print_price_ignores_first_edition_and_reverse_prices():
    from cardsnipe.bargains import plain_printing_price, printing_prices, stale_reference
    text = ("Near Mint Comparison Prices\nMarket prices for alternative printings and conditions\n"
            "1st Edition Holofoil:\t$123.59\tUnlimited Holofoil:\t$39.76\nPrice Points \n"
            "Near Mint Unlimited Holofoil\nMarket Price\t$39.76\n")
    assert plain_printing_price(printing_prices(text)) == 39.76
    assert plain_printing_price({"Holofoil": 5.0, "Reverse Holofoil": 9.0}) == 5.0
    assert plain_printing_price({"1st Edition Holofoil": 120.0}) is None
    assert stale_reference("TCGplayer browser · BoC FX 1.4") and not stale_reference("TCGplayer plain print · BoC FX 1.4")
    assert not stale_reference("") and not stale_reference("manual")


def test_reprint_only_results_are_not_priced_as_the_original():
    reprint = {"name": "Rocket's Zapdos", "number": "#15/132", "set": "Celebrations: Classic Collection", "price": 2.99}
    assert pick_product([reprint], "Rocket's Zapdos 15/132 Gym Challenge Holo") is None
    assert pick_product([reprint], "Rocket's Zapdos 15/132 Celebrations Classic Collection") == reprint


def test_condition_price_is_read_for_the_plain_print():
    from cardsnipe.bargains import condition_market_price, plain_printing, sold_last_3_months
    text = ("Near Mint Comparison Prices\nHolofoil:\t$6.39\nPrice Points \nLightly Played Holofoil\n"
            "Market Price\t$5.74\nMost Recent Sale\t$6.99\nTotal Sold:\t111\tAvg. Daily Sold:\t1\n")
    assert condition_market_price(text, "Lightly Played", "Holofoil") == 5.74
    assert condition_market_price(text, "Lightly Played", "Reverse Holofoil") is None
    assert sold_last_3_months(text) == 111
    assert plain_printing({"1st Edition Holofoil": 120.0, "Unlimited Holofoil": 40.0}) == ("Unlimited Holofoil", 40.0)


def test_first_edition_and_reverse_holo_are_priced_as_their_own_print():
    from cardsnipe.bargains import title_printing, wanted_print

    assert eligible("Lugia VSTAR 139/195 reverse holo Silver Tempest")
    assert eligible("Gengar 5/62 Fossil 1st Edition Holo")
    assert wanted_print("Snivy 11/149 Rev Holo Boundaries Crossed") == "reverse"
    assert wanted_print("Gengar 5/62 Fossil 1st Ed Holo") == "1st" and wanted_print("Gengar 5/62 Fossil Holo") is None
    prices = {"Unlimited Holofoil": 140.0, "1st Edition Holofoil": 610.0}
    assert title_printing(prices, "Gengar 5/62 Fossil 1st Edition Holo") == ("1st Edition Holofoil", 610.0)
    assert title_printing(prices, "Gengar 5/62 Fossil Holo") == ("Unlimited Holofoil", 140.0)
    # A print the product page does not list is never priced as another print.
    assert title_printing({"Holofoil": 3.0}, "Snivy 11/149 Reverse Holo") == (None, None)


def test_japanese_e_card_and_vs_series_are_not_priced_as_english():
    for title in ("Raichu 081/128 1ED Pokemon Card E", "Pokemon Card Game Card-e Blastoise 108/128 Holo",
                  "Karin's Magmar Pokemon Card VS 088/141", "Excellent Ninetales Card E Pokemon Card Wind From The Sea 022/087"):
        assert not eligible(title), title
    assert eligible("Blastoise 2/165 Expedition Holo")


def test_name_search_leaves_print_words_out():
    from cardsnipe.bargains import name_query

    assert name_query("1st Edition Fossil Gengar Holographic Pokemon Card") == "Fossil Gengar"
    assert name_query("Rayquaza Delta Species Reverse Holo") == "Rayquaza Delta Species"


def test_reverse_holo_price_is_read_from_the_selected_print_page():
    from cardsnipe.bargains import tcgplayer_market

    class Browser:
        url = ""

        def get(self, url):
            self.url = url

        def js(self, script):
            return [{"name": "Snivy", "number": "#11/149", "price": 0.43, "set": "Boundaries Crossed",
                     "url": "https://www.tcgplayer.com/product/89380/snivy?page=1"}] if "product-card" in script else None

        def wait_until(self, predicate, timeout=0):
            return bool(predicate())

        def page_text(self):
            if "Printing=Reverse+Holofoil" in self.url:
                return "Price Points\nNear Mint Reverse Holofoil\nMarket Price $1.25\nMarket Price"
            return "Price Points\nNear Mint Normal\nMarket Price $0.43\nMarket Price"

    result = tcgplayer_market(Browser(), "Snivy 11/149 Reverse Holo Boundaries Crossed")
    assert result["printing"] == "Reverse Holofoil" and result["price"] == 1.25


def test_psa_label_set_codes_become_set_names():
    from cardsnipe.bargains import expand_set_codes, name_query
    from cardsnipe.slabs import raw_title

    title = expand_set_codes(raw_title("Pokemon 2025 PFL Mega Charizard X ex 125 SIR PSA 9 157798891"))
    assert name_query(title) == "Phantasmal Flames Mega Charizard X ex 125"
    meowth = "2025 POKEMON DRI EN-DESTINED RIVALS ILLUSTRATION RARE TEAM ROCKET'S MEOWTH PSA 9"
    assert name_query(expand_set_codes(raw_title(meowth))) == "DESTINED RIVALS TEAM ROCKET'S MEOWTH"
    assert name_query(raw_title("2023 POKEMON SWORD & SHIELD CROWN ZENITH #GG06 FULL ART/MANAPHY PSA 9")) == "CROWN ZENITH MANAPHY"
    # Words that only look like codes stay as they are.
    assert expand_set_codes("Mew Holo PSA 9") == "Mew Holo PSA 9"
    assert expand_set_codes("pre-release Pikachu") == "pre-release Pikachu"
    assert expand_set_codes("Pre En Leafeon Ex 006/131") == "Prismatic Evolutions Leafeon Ex 006/131"


def test_name_match_uses_any_set_part_and_a_bare_number():
    from cardsnipe.bargains import _pick_by_name

    gallery = [{"name": "Manaphy", "set": "SWSH: Crown Zenith: Galarian Gallery", "number": "", "price": 5.96}]
    assert _pick_by_name(gallery, "CROWN ZENITH MANAPHY")["price"] == 5.96
    flames = [{"name": f"Mega Charizard X ex - {n}/094", "set": "ME02: Phantasmal Flames", "number": f"#{n}/094", "price": p}
              for n, p in (("013", 2.0), ("125", 503.77), ("130", 90.0))]
    assert _pick_by_name(flames, "Phantasmal Flames Mega Charizard X ex 125")["price"] == 503.77
    assert _pick_by_name(flames, "Phantasmal Flames Mega Charizard X ex") is None  # which one is unknown: no guess
    assert _pick_by_name(flames, "2025 Phantasmal Flames Mega Charizard X ex PSA 9") is None  # year and grade are not numbers
