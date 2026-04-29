from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('create-tournament/', views.create_tournament, name='create_tournament'),
    path('register-player/', views.register_player, name='register_player'),
    path('create-match/', views.create_match, name='create_match'),
    path('add-result/', views.add_result, name='add_result'),
    path('performance/', views.add_performance, name='performance'),
    path('rank-history/', views.rank_history_page, name='rank_history'),
    path('player-accounts/', views.player_accounts_page, name='player_accounts'),
    path('rounds/', views.rounds_page, name='rounds'),
    path('report/', views.report, name='report'),
    path('seed-bracket/', views.seed_bracket, name='seed_bracket'),
    path('captain-team-registration/', views.captain_team_registration, name='captain_team_registration'),
    path('generate-next-round/', views.generate_next_round, name='generate_next_round'),
    path('tournament-winner/', views.tournament_winner_page, name='tournament_winner'),
    
]