

from django.contrib import admin
from .models import (
    Region, Clan, Player, ShippingAddress, RankHistory,
    Platform, PlayerAccounts, Hero, Tournament,
    TournamentRegistration, Team, Match, TeamMatch, Performance, Round, SingleElimination, RoundRobin
)

admin.site.register(Region)
admin.site.register(Clan)
admin.site.register(Player)
admin.site.register(ShippingAddress)
admin.site.register(RankHistory)
admin.site.register(Platform)
admin.site.register(PlayerAccounts)
admin.site.register(Hero)
admin.site.register(Tournament)
admin.site.register(TournamentRegistration)
admin.site.register(Team)
admin.site.register(Match)
admin.site.register(TeamMatch)
admin.site.register(Performance)
admin.site.register(Round)
admin.site.register(SingleElimination)
admin.site.register(RoundRobin)