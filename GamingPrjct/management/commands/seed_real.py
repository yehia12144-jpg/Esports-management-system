"""
Realistic seed command for the esports tournament database.

Run with:
    python manage.py seed_real
    python manage.py seed_real --flush   # wipes existing rows first

Seeds the database with realistic esports data:
- Regions mirror real competitive circuits
- Heroes are Valorant agents with real roles
- Tournaments support both Single Elimination and Round Robin
- Players use real pro-style handles
- Teams are distributed better for captain registration, match creation, and bracket seeding
- Matches, rounds, and performances are coherent for testing

Every table gets enough rows for strong testing.
"""

from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from GamingPrjct.models import (
    Region,
    Clan,
    Player,
    ShippingAddress,
    RankHistory,
    Platform,
    PlayerAccounts,
    Hero,
    Tournament,
    TournamentRegistration,
    Team,
    Match,
    TeamMatch,
    Performance,
    Round,
    SingleElimination,
    RoundRobin,
)


class Command(BaseCommand):
    help = "Seed the database with realistic esports data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Delete existing rows in all seeded tables before inserting.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["flush"]:
            self._flush()

        self.stdout.write(self.style.MIGRATE_HEADING("Seeding esports database..."))

        regions = self._seed_regions()
        platforms = self._seed_platforms()
        heroes = self._seed_heroes()

        clans = self._seed_clans_shell()
        players = self._seed_players(regions, clans)

        self._assign_clan_leaders(clans, players)

        self._seed_shipping_addresses(players)
        self._seed_rank_histories(players)
        self._seed_player_accounts(players, platforms)

        tournaments = self._seed_tournaments(regions)
        self._seed_tournament_formats(tournaments)
        self._seed_tournament_registrations(players, tournaments)

        teams = self._seed_teams(players, tournaments, clans)
        matches = self._seed_matches(teams, tournaments)
        self._seed_team_matches(teams, matches)
        self._seed_rounds(matches, teams)
        self._seed_performances(players, heroes, matches)

        self.stdout.write(self.style.SUCCESS("\n✓ Seed complete."))
        self._print_summary()
        self._print_testing_notes()

    # ------------------------------------------------------------ #
    # Flush
    # ------------------------------------------------------------ #
    def _flush(self):
        self.stdout.write(self.style.WARNING("Flushing existing data..."))
        for model in [
            Performance,
            Round,
            TeamMatch,
            Match,
            Team,
            TournamentRegistration,
            SingleElimination,
            RoundRobin,
            Tournament,
            PlayerAccounts,
            RankHistory,
            ShippingAddress,
            Player,
            Clan,
            Hero,
            Platform,
            Region,
        ]:
            count = model.objects.all().delete()[0]
            if count:
                self.stdout.write(f"  - Deleted {count} from {model.__name__}")

    # ------------------------------------------------------------ #
    # Regions
    # ------------------------------------------------------------ #
    def _seed_regions(self):
        names = [
            "North America",
            "Europe, Middle East & Africa",
            "Pacific",
            "South America",
            "China",
        ]
        objs = []
        for name in names:
            obj, _ = Region.objects.get_or_create(region_name=name)
            objs.append(obj)
        self.stdout.write(f"  ✓ Regions: {len(objs)}")
        return objs

    # ------------------------------------------------------------ #
    # Platforms
    # ------------------------------------------------------------ #
    def _seed_platforms(self):
        names = ["PC", "PlayStation 5", "Xbox Series X", "Nintendo Switch", "Mobile"]
        objs = []
        for name in names:
            obj, _ = Platform.objects.get_or_create(platform_name=name)
            objs.append(obj)
        self.stdout.write(f"  ✓ Platforms: {len(objs)}")
        return objs

    # ------------------------------------------------------------ #
    # Heroes
    # ------------------------------------------------------------ #
    def _seed_heroes(self):
        roster = [
            ("Jett", "Duelist"),
            ("Raze", "Duelist"),
            ("Phoenix", "Duelist"),
            ("Reyna", "Duelist"),
            ("Sage", "Sentinel"),
            ("Cypher", "Sentinel"),
            ("Killjoy", "Sentinel"),
            ("Omen", "Controller"),
            ("Brimstone", "Controller"),
            ("Viper", "Controller"),
            ("Sova", "Initiator"),
            ("Breach", "Initiator"),
            ("Skye", "Initiator"),
        ]
        objs = []
        for name, role in roster:
            obj, _ = Hero.objects.get_or_create(hero_name=name, defaults={"role": role})
            if obj.role != role:
                obj.role = role
                obj.save()
            objs.append(obj)
        self.stdout.write(f"  ✓ Heroes: {len(objs)}")
        return objs

    # ------------------------------------------------------------ #
    # Clans
    # ------------------------------------------------------------ #
    def _seed_clans_shell(self):
        names = [
            "Sentinels",
            "Fnatic",
            "Team Liquid",
            "LOUD",
            "DRX",
            "Paper Rex",
        ]
        objs = []
        for name in names:
            obj, _ = Clan.objects.get_or_create(clan_name=name)
            objs.append(obj)
        self.stdout.write(f"  ✓ Clans (shells): {len(objs)}")
        return objs

    # ------------------------------------------------------------ #
    # Players
    # ------------------------------------------------------------ #
    def _seed_players(self, regions, clans):
        na, emea, pac, sa, cn = regions
        sentinels, fnatic, liquid, loud, drx, prx = clans

        roster = [
            ("TenZ",        "tenz@sentinels.gg",      na,   sentinels),
            ("ShahZaM",     "shahzam@sentinels.gg",   na,   sentinels),
            ("Sick",        "sick@sentinels.gg",      na,   sentinels),
            ("Boaster",     "boaster@fnatic.com",     emea, fnatic),
            ("Derke",       "derke@fnatic.com",       emea, fnatic),
            ("Leo",         "leo@fnatic.com",         emea, fnatic),
            ("nAts",        "nats@teamliquid.com",    emea, liquid),
            ("Redgar",      "redgar@teamliquid.com",  emea, liquid),
            ("aspas",       "aspas@loud.gg",          sa,   loud),
            ("saadhak",     "saadhak@loud.gg",        sa,   loud),
            ("Less",        "less@loud.gg",           sa,   loud),
            ("stax",        "stax@drx.gg",            pac,  drx),
            ("Rb",          "rb@drx.gg",              pac,  drx),
            ("f0rsakeN",    "f0rsaken@paperrex.com",  pac,  prx),
            ("mindfreak",   "mindfreak@paperrex.com", pac,  prx),
        ]

        objs = []
        for username, email, region, clan in roster:
            obj, _ = Player.objects.get_or_create(
                username=username,
                defaults={"email": email, "region": region, "clan": clan},
            )
            if obj.email != email or obj.region_id != region.pk or obj.clan_id != clan.pk:
                obj.email = email
                obj.region = region
                obj.clan = clan
                obj.save()
            objs.append(obj)

        self.stdout.write(f"  ✓ Players: {len(objs)}")
        return objs

    def _assign_clan_leaders(self, clans, players):
        leader_map = {
            "Sentinels": "ShahZaM",
            "Fnatic": "Boaster",
            "Team Liquid": "nAts",
            "LOUD": "saadhak",
            "DRX": "stax",
            "Paper Rex": "f0rsakeN",
        }
        by_username = {p.username: p for p in players}
        for clan in clans:
            leader = by_username.get(leader_map.get(clan.clan_name))
            if leader and clan.leader_id != leader.pk:
                clan.leader = leader
                clan.save()
        self.stdout.write("  ✓ Clan leaders assigned")

    # ------------------------------------------------------------ #
    # Shipping addresses
    # ------------------------------------------------------------ #
    def _seed_shipping_addresses(self, players):
        addresses = {
            "TenZ":      ("1234 Granville St", "Vancouver", "V6Z 1M1"),
            "ShahZaM":   ("500 Market St", "San Francisco", "94105"),
            "Sick":      ("742 Broadway", "New York", "10003"),
            "Boaster":   ("221B Baker St", "London", "NW1 6XE"),
            "Derke":     ("Aleksanterinkatu 15", "Helsinki", "00100"),
            "Leo":       ("Drottninggatan 71", "Stockholm", "111 36"),
            "nAts":      ("Tverskaya St 12", "Moscow", "125009"),
            "Redgar":    ("Nevsky Prospekt 28", "Saint Petersburg", "191186"),
            "aspas":     ("Av. Paulista 1578", "São Paulo", "01310-200"),
            "saadhak":   ("Av. 9 de Julio 1925", "Buenos Aires", "C1073ABA"),
            "Less":      ("Av. Atlântica 2000", "Rio de Janeiro", "22021-001"),
            "stax":      ("Gangnam-daero 396", "Seoul", "06236"),
            "Rb":        ("Jongno 1-ga", "Seoul", "03154"),
            "f0rsakeN":  ("Orchard Rd 290", "Singapore", "238859"),
            "mindfreak": ("Bukit Bintang 188", "Kuala Lumpur", "55100"),
        }
        count = 0
        for player in players:
            if player.username not in addresses:
                continue
            street, city, zipcode = addresses[player.username]
            _, created = ShippingAddress.objects.get_or_create(
                player=player,
                defaults={"street": street, "city": city, "zipcode": zipcode},
            )
            if created:
                count += 1
        self.stdout.write(f"  ✓ Shipping addresses: {count} new")

    # ------------------------------------------------------------ #
    # Rank history
    # ------------------------------------------------------------ #
    def _seed_rank_histories(self, players):
        base_mmrs = {
            "TenZ":      (580, 610, 645),
            "ShahZaM":   (520, 535, 550),
            "Sick":      (510, 525, 540),
            "Boaster":   (490, 510, 530),
            "Derke":     (570, 600, 630),
            "Leo":       (540, 560, 585),
            "nAts":      (550, 575, 600),
            "Redgar":    (495, 515, 535),
            "aspas":     (600, 630, 660),
            "saadhak":   (515, 540, 560),
            "Less":      (520, 545, 570),
            "stax":      (505, 525, 545),
            "Rb":        (530, 555, 580),
            "f0rsakeN":  (590, 620, 650),
            "mindfreak": (525, 550, 575),
        }
        count = 0
        for player in players:
            snapshots = base_mmrs.get(player.username, (500, 520, 540))
            for mmr in snapshots:
                _, created = RankHistory.objects.get_or_create(player=player, mmr=mmr)
                if created:
                    count += 1
        self.stdout.write(f"  ✓ Rank history rows: {count} new")

    # ------------------------------------------------------------ #
    # Player accounts
    # ------------------------------------------------------------ #
    def _seed_player_accounts(self, players, platforms):
        by_name = {p.platform_name: p for p in platforms}
        pc = by_name["PC"]
        ps5 = by_name["PlayStation 5"]
        xbox = by_name["Xbox Series X"]

        count = 0
        for player in players:
            _, c1 = PlayerAccounts.objects.get_or_create(
                player=player,
                platform=pc,
                defaults={"account_username": f"{player.username}#PC"},
            )
            count += int(c1)

            console = ps5 if player.pk % 2 == 0 else xbox
            _, c2 = PlayerAccounts.objects.get_or_create(
                player=player,
                platform=console,
                defaults={"account_username": f"{player.username}_{console.platform_name[:3]}"},
            )
            count += int(c2)

        self.stdout.write(f"  ✓ Player accounts: {count} new")

    # ------------------------------------------------------------ #
    # Tournaments
    # ------------------------------------------------------------ #
    def _seed_tournaments(self, regions):
        na, emea, pac, sa, cn = regions
        data = [
            ("VCT Masters Madrid",        date(2026, 3, 14), Decimal("500000.00"),  emea),
            ("VCT Masters Shanghai",      date(2026, 6, 1),  Decimal("1000000.00"), cn),
            ("VCT Champions Los Angeles", date(2026, 8, 1),  Decimal("2250000.00"), na),
            ("VCT Americas Stage 1",      date(2026, 2, 8),  Decimal("250000.00"),  na),
            ("VCT EMEA Stage 1",          date(2026, 2, 15), Decimal("250000.00"),  emea),
            ("VCT Pacific Kickoff",       date(2026, 1, 18), Decimal("150000.00"),  pac),
        ]
        objs = []
        for name, start, prize, region in data:
            obj, _ = Tournament.objects.get_or_create(
                name=name,
                defaults={"start_date": start, "prize_pool": prize, "region": region},
            )
            objs.append(obj)
        self.stdout.write(f"  ✓ Tournaments: {len(objs)}")
        return objs

    # ------------------------------------------------------------ #
    # Tournament formats
    # ------------------------------------------------------------ #
    def _seed_tournament_formats(self, tournaments):
        single_elim_indices = [0, 1, 2]
        round_robin_indices = [3, 4, 5]

        se_count = 0
        for i in single_elim_indices:
            _, created = SingleElimination.objects.get_or_create(
                tournament=tournaments[i],
                defaults={
                    "bracket_size": 8 if i < 2 else 16,
                    "seeding_rules": "Seeded by MMR",
                },
            )
            se_count += int(created)

        rr_count = 0
        for i in round_robin_indices:
            _, created = RoundRobin.objects.get_or_create(
                tournament=tournaments[i],
                defaults={
                    "group_stages": 2,
                    "point_systems": "3 points win / 1 point draw / 0 points loss",
                },
            )
            rr_count += int(created)

        self.stdout.write(f"  ✓ SingleElimination: {se_count} new, RoundRobin: {rr_count} new")

    # ------------------------------------------------------------ #
    # Tournament registrations
    # ------------------------------------------------------------ #
    def _seed_tournament_registrations(self, players, tournaments):
        by_username = {p.username: p for p in players}
        madrid, shanghai, champions, americas, emea_stage, pacific = tournaments

        registrations = [
            ("TenZ", champions, 2),
            ("ShahZaM", champions, 4),
            ("Sick", americas, 6),
            ("Boaster", madrid, 1),
            ("Derke", madrid, 2),
            ("Leo", emea_stage, 3),
            ("nAts", emea_stage, 2),
            ("Redgar", emea_stage, 4),
            ("aspas", shanghai, 1),
            ("saadhak", shanghai, 2),
            ("Less", shanghai, 3),
            ("stax", pacific, 2),
            ("Rb", pacific, 3),
            ("f0rsakeN", pacific, 1),
            ("mindfreak", pacific, 4),
        ]

        count = 0
        for username, tournament, seed in registrations:
            player = by_username.get(username)
            if not player:
                continue
            _, created = TournamentRegistration.objects.get_or_create(
                player=player,
                tournament=tournament,
                defaults={"seed_rank": seed},
            )
            count += int(created)

        self.stdout.write(f"  ✓ Tournament registrations: {count} new")

    # ------------------------------------------------------------ #
    # Teams
    # ------------------------------------------------------------ #
    def _seed_teams(self, players, tournaments, clans):
        by_username = {p.username: p for p in players}
        by_clan = {c.clan_name: c for c in clans}
        by_tournament = {t.name: t for t in tournaments}

        data = [
            ("Sentinels",      "ShahZaM",  "VCT Champions Los Angeles", "Sentinels"),
            ("Fnatic",         "Boaster",  "VCT Champions Los Angeles", "Fnatic"),
            ("LOUD",           "saadhak",  "VCT Champions Los Angeles", "LOUD"),
            ("Paper Rex",      "f0rsakeN", "VCT Champions Los Angeles", "Paper Rex"),

            ("DRX",            "stax",     "VCT Pacific Kickoff",       "DRX"),
            ("PRX Academy",    "mindfreak","VCT Pacific Kickoff",       "Paper Rex"),
            ("Pacific Tigers", "Rb",       "VCT Pacific Kickoff",       "DRX"),
            ("Pacific Storm",  "f0rsakeN", "VCT Pacific Kickoff",       "Paper Rex"),

            ("Team Liquid",    "nAts",     "VCT EMEA Stage 1",          "Team Liquid"),
            ("Fnatic Rising",  "Leo",      "VCT EMEA Stage 1",          "Fnatic"),
            ("EMEA Falcons",   "Boaster",  "VCT EMEA Stage 1",          "Fnatic"),
            ("Liquid Next",    "Redgar",   "VCT EMEA Stage 1",          "Team Liquid"),

            ("Shanghai LOUD",  "aspas",    "VCT Masters Shanghai",      "LOUD"),
            ("Shanghai PRX",   "f0rsakeN", "VCT Masters Shanghai",      "Paper Rex"),
            ("Shanghai DRX",   "stax",     "VCT Masters Shanghai",      "DRX"),
            ("Shanghai SEN",   "TenZ",     "VCT Masters Shanghai",      "Sentinels"),
        ]

        objs = []
        for team_name, captain_username, tournament_name, clan_name in data:
            captain = by_username.get(captain_username)
            clan = by_clan.get(clan_name)
            tournament = by_tournament.get(tournament_name)

            obj, _ = Team.objects.get_or_create(
                team_name=team_name,
                defaults={
                    "team_captain": captain,
                    "tournament": tournament,
                    "clan": clan,
                },
            )

            dirty = False
            if captain and obj.team_captain_id != captain.pk:
                obj.team_captain = captain
                dirty = True
            if tournament and obj.tournament_id != tournament.pk:
                obj.tournament = tournament
                dirty = True
            if clan and obj.clan_id != clan.pk:
                obj.clan = clan
                dirty = True

            if dirty:
                obj.save()

            objs.append(obj)

        self.stdout.write(f"  ✓ Teams: {len(objs)}")
        return objs

    # ------------------------------------------------------------ #
    # Matches
    # ------------------------------------------------------------ #
    def _seed_matches(self, teams, tournaments):
        by_name = {t.team_name: t for t in teams}
        by_tname = {t.name: t for t in tournaments}

        data = [
            (by_name["Sentinels"],      "2-1", "VCT Champions Los Angeles"),
            (by_name["LOUD"],           "2-0", "VCT Champions Los Angeles"),

            (by_name["DRX"],            "2-1", "VCT Pacific Kickoff"),
            (by_name["Pacific Storm"],  "2-0", "VCT Pacific Kickoff"),

            (by_name["Team Liquid"],    "2-0", "VCT EMEA Stage 1"),
            (by_name["Fnatic Rising"],  "2-1", "VCT EMEA Stage 1"),

            (by_name["Shanghai LOUD"],  "3-1", "VCT Masters Shanghai"),
            (by_name["Shanghai PRX"],   "3-2", "VCT Masters Shanghai"),
        ]

        objs = []
        for winner, score, tname in data:
            tournament = by_tname[tname]
            obj = Match.objects.create(
                winner_team=winner,
                score=score,
                tournament=tournament
            )
            objs.append(obj)

        self.stdout.write(f"  ✓ Matches: {len(objs)}")
        return objs

    # ------------------------------------------------------------ #
    # TeamMatch
    # ------------------------------------------------------------ #
    def _seed_team_matches(self, teams, matches):
        by_name = {t.team_name: t for t in teams}

        pairings = [
            (matches[0], by_name["Sentinels"],     by_name["Fnatic"]),
            (matches[1], by_name["LOUD"],          by_name["Paper Rex"]),

            (matches[2], by_name["DRX"],           by_name["PRX Academy"]),
            (matches[3], by_name["Pacific Storm"], by_name["Pacific Tigers"]),

            (matches[4], by_name["Team Liquid"],   by_name["EMEA Falcons"]),
            (matches[5], by_name["Fnatic Rising"], by_name["Liquid Next"]),

            (matches[6], by_name["Shanghai LOUD"], by_name["Shanghai SEN"]),
            (matches[7], by_name["Shanghai PRX"],  by_name["Shanghai DRX"]),
        ]

        count = 0
        for match, team_a, team_b in pairings:
            for team in (team_a, team_b):
                _, created = TeamMatch.objects.get_or_create(team=team, match=match)
                count += int(created)

        self.stdout.write(f"  ✓ TeamMatch rows: {count} new")

    # ------------------------------------------------------------ #
    # Rounds
    # ------------------------------------------------------------ #
    def _seed_rounds(self, matches, teams):
        by_name = {t.team_name: t for t in teams}

        round_plans = [
            (0, ["Sentinels", "Fnatic", "Sentinels"]),
            (1, ["LOUD", "LOUD"]),
            (2, ["DRX", "PRX Academy", "DRX"]),
            (3, ["Pacific Storm", "Pacific Storm"]),
            (4, ["Team Liquid", "Team Liquid"]),
            (5, ["Fnatic Rising", "Liquid Next", "Fnatic Rising"]),
            (6, ["Shanghai LOUD", "Shanghai SEN", "Shanghai LOUD", "Shanghai LOUD"]),
            (7, ["Shanghai PRX", "Shanghai DRX", "Shanghai PRX", "Shanghai DRX", "Shanghai PRX"]),
        ]

        count = 0
        for match_idx, winners in round_plans:
            match = matches[match_idx]
            for winner_name in winners:
                Round.objects.create(match=match, winner_team=by_name[winner_name])
                count += 1

        self.stdout.write(f"  ✓ Rounds: {count}")

    # ------------------------------------------------------------ #
    # Performances
    # ------------------------------------------------------------ #
    def _seed_performances(self, players, heroes, matches):
        by_username = {p.username: p for p in players}
        by_hero = {h.hero_name: h for h in heroes}

        perfs = [
            ("TenZ",      "Jett",      0, True,  26, 3, 14),
            ("ShahZaM",   "Sova",      0, True,  18, 7, 12),
            ("Boaster",   "Omen",      0, False, 15, 8, 15),
            ("Derke",     "Phoenix",   0, False, 20, 4, 15),

            ("aspas",     "Jett",      1, True,  24, 4, 11),
            ("saadhak",   "Omen",      1, True,  15, 9, 13),
            ("f0rsakeN",  "Raze",      1, False, 21, 3, 16),
            ("mindfreak", "Viper",     1, False, 14, 7, 17),

            ("stax",      "Cypher",    2, True,  17, 9, 13),
            ("Rb",        "Reyna",     2, True,  21, 3, 14),
            ("mindfreak", "Viper",     2, False, 16, 8, 10),

            ("f0rsakeN",  "Jett",      3, True,  23, 6, 9),
            ("Rb",        "Raze",      3, False, 13, 4, 15),

            ("nAts",      "Cypher",    4, True,  18, 8, 10),
            ("Redgar",    "Breach",    4, True,  14, 11, 11),
            ("Boaster",   "Brimstone", 4, False, 10, 8, 15),

            ("Leo",       "Sova",      5, True,  17, 9, 15),
            ("Redgar",    "Breach",    5, False, 12, 10, 17),

            ("aspas",     "Jett",      6, True,  25, 4, 12),
            ("TenZ",      "Jett",      6, False, 20, 5, 16),

            ("f0rsakeN",  "Raze",      7, True,  22, 5, 14),
            ("stax",      "Killjoy",   7, False, 16, 6, 15),
        ]

        count = 0
        for username, hero_name, match_idx, is_winner, k, a, d in perfs:
            player = by_username.get(username)
            hero = by_hero.get(hero_name)
            if not (player and hero):
                continue
            Performance.objects.create(
                player=player,
                hero=hero,
                match=matches[match_idx],
                is_winner=is_winner,
                kills=k,
                assists=a,
                deaths=d,
            )
            count += 1

        self.stdout.write(f"  ✓ Performances: {count}")

    # ------------------------------------------------------------ #
    # Summary
    # ------------------------------------------------------------ #
    def _print_summary(self):
        self.stdout.write(self.style.HTTP_INFO("\nRow counts:"))
        for model in [
            Region, Platform, Hero, Clan, Player, ShippingAddress, RankHistory,
            PlayerAccounts, Tournament, SingleElimination, RoundRobin,
            TournamentRegistration, Team, Match, TeamMatch, Round, Performance,
        ]:
            self.stdout.write(f"  {model.__name__:<24} {model.objects.count()}")

    def _print_testing_notes(self):
        self.stdout.write(self.style.HTTP_INFO("\nTesting notes:"))
        self.stdout.write("  - Use ShahZaM to register Sentinels as captain")
        self.stdout.write("  - Use Boaster to register Fnatic / EMEA teams as captain")
        self.stdout.write("  - Try wrong captain on a team to test captain validation")
        self.stdout.write("  - Try cross-region player registration to test region locking")
        self.stdout.write("  - Use Champions Los Angeles, Pacific Kickoff, or EMEA Stage 1 for bracket tests")