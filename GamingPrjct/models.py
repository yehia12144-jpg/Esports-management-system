from django.db import models

from django.db import models

# Region
class Region(models.Model):
    region_id = models.AutoField(primary_key=True)
    region_name = models.CharField(max_length=100)

    def __str__(self):
        return self.region_name


# Clan
class Clan(models.Model):
    clan_id = models.AutoField(primary_key=True)
    clan_name = models.CharField(max_length=100)
    leader = models.ForeignKey(
    'Player',
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='led_clans'
)
    

    def __str__(self):
        return self.clan_name


# Player
class Player(models.Model):
    player_id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=80, unique=True)
    email = models.EmailField(unique=True)
    region = models.ForeignKey(Region, on_delete=models.CASCADE)      #cascade = if region deleted all players in it deleted
    clan = models.ForeignKey(Clan, on_delete=models.SET_NULL, null=True, blank=True)    #can be empty in db and forms
                                          #set null = if clan is deleted player stays but clan becomes null
    def __str__(self):
        return self.username    # django: instead of showing player object, it shows username
    

class ShippingAddress(models.Model):
    address_id = models.AutoField(primary_key=True)
    street = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    zipcode = models.CharField(max_length=20)
    player = models.OneToOneField(Player, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.street}, {self.city}"


class RankHistory(models.Model):
    rank_history_id = models.AutoField(primary_key=True)
    mmr = models.IntegerField(default=0)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.player.username} - {self.mmr}"


class Platform(models.Model):
    platform_id = models.AutoField(primary_key=True)
    platform_name = models.CharField(max_length=80)

    def __str__(self):
        return self.platform_name


class PlayerAccounts(models.Model):
    account_id = models.AutoField(primary_key=True)
    account_username = models.CharField(max_length=100)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    platform = models.ForeignKey(Platform, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('player', 'platform')

    def __str__(self):
        return f"{self.account_username} - {self.platform.platform_name}"



class Hero(models.Model):
    hero_id = models.AutoField(primary_key=True)
    hero_name = models.CharField(max_length=80)
    role = models.CharField(max_length=50)

    def __str__(self):
        return self.hero_name


class Tournament(models.Model):
    tournament_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    start_date = models.DateField()
    prize_pool = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    region = models.ForeignKey(Region, on_delete=models.CASCADE)

    def __str__(self):
        return self.name


class TournamentRegistration(models.Model):
    registration_id = models.AutoField(primary_key=True)
    registration_date = models.DateField(auto_now_add=True)
    seed_rank = models.IntegerField(null=True, blank=True)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('player', 'tournament')

    def __str__(self):
        return f"{self.player.username} - {self.tournament.name}"


class Team(models.Model):
    team_id = models.AutoField(primary_key=True)
    team_name = models.CharField(max_length=100)
    team_captain = models.ForeignKey(Player, on_delete=models.SET_NULL, null=True, blank=True)
    tournament = models.ForeignKey(Tournament, on_delete=models.SET_NULL, null=True, blank=True)
    clan = models.ForeignKey(Clan, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.team_name



class Match(models.Model):
    match_id = models.AutoField(primary_key=True)
    winner_team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True)
    score = models.CharField(max_length=20, null=True, blank=True)
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)

    def __str__(self):
        return f"Match {self.match_id}"


class TeamMatch(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    match = models.ForeignKey(Match, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('team', 'match')

    def __str__(self):
        return f"{self.team.team_name} - Match {self.match.match_id}"


class Performance(models.Model):
    performance_id = models.AutoField(primary_key=True)
    is_winner = models.BooleanField(default=False)
    kills = models.IntegerField(default=0)
    assists = models.IntegerField(default=0)
    deaths = models.IntegerField(default=0)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    hero = models.ForeignKey(Hero, on_delete=models.CASCADE)
    match = models.ForeignKey(Match, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.player.username} performance"


class Round(models.Model):
    round_id = models.AutoField(primary_key=True)
    match = models.ForeignKey(Match, on_delete=models.CASCADE)
    winner_team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Round {self.round_id}"
    

class SingleElimination(models.Model):
    tournament = models.OneToOneField(Tournament, on_delete=models.CASCADE, primary_key=True)
    bracket_size = models.IntegerField()
    seeding_rules = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"Single Elimination - {self.tournament.name}"


class RoundRobin(models.Model):
    tournament = models.OneToOneField(Tournament, on_delete=models.CASCADE, primary_key=True)
    group_stages = models.IntegerField()
    point_systems = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"Round Robin - {self.tournament.name}"    