from django.db import models
from django.shortcuts import render, redirect
from django.db.models import Count, Sum
from .models import (
    Tournament, Player, TournamentRegistration, Region,
    Team, Match, TeamMatch, Performance,
    SingleElimination, RoundRobin,
    RankHistory, Platform, PlayerAccounts, Hero, Round, 
)


def home(request):
    return render(request, 'home.html')

#m3ana
def create_tournament(request):
    regions = Region.objects.all() #gets all regions from database

    if request.method == 'POST':    #only run creation when user clicks create
        name = request.POST.get('name')
        start_date = request.POST.get('start_date')
        prize_pool = request.POST.get('prize_pool')     #take values from form inputs
        region_id = request.POST.get('region')
        format_type = request.POST.get('format_type')

        region = Region.objects.get(region_id=region_id)    #convert id to actual region object

        tournament = Tournament.objects.create(     #this creates the main tournament
            name=name,
            start_date=start_date,
            prize_pool=prize_pool,
            region=region
        )

        if format_type == 'single':           #if format type 'single' then:
            bracket_size = request.POST.get('bracket_size')                 #get extra
            seeding_rules = request.POST.get('seeding_rules')                         # fields.    "JS part"

            SingleElimination.objects.create(
                tournament=tournament,
                bracket_size=bracket_size,   #save it
                seeding_rules=seeding_rules
            )

        elif format_type == 'round_robin':
            group_stages = request.POST.get('group_stages')      #roundrobin and it is fields
            point_systems = request.POST.get('point_systems')

            RoundRobin.objects.create(
                tournament=tournament,          #saving its details
                group_stages=group_stages,
                point_systems=point_systems
            )

        return redirect('home')    #after creation go back to home page

    return render(request, 'create_tournament.html', {   #if not submitted just show the page with regions dropdown
        'regions': regions
    })


def register_player(request):
    players = Player.objects.all()      #gets all players and tournaments
    tournaments = Tournament.objects.all()       
    error = None   #prepare error variable

    if request.method == 'POST':     #if user clicked submit button
        player_id = request.POST.get('player')
        tournament_id = request.POST.get('tournament')   #takes values from form
        seed_rank = request.POST.get('seed_rank')

        player = Player.objects.get(player_id=player_id)
        tournament = Tournament.objects.get(tournament_id=tournament_id)

        # REGION LOCKING
        if player.region_id != tournament.region_id:
            error = "This player cannot register for a tournament in a different region."
        else:
            # prevent duplicate registration
            if not TournamentRegistration.objects.filter(player=player, tournament=tournament).exists():
                TournamentRegistration.objects.create(
                    player=player,
                    tournament=tournament,
                    seed_rank=seed_rank
                )
                return redirect('home')
            else:
                error = "This player is already registered in this tournament."

    return render(request, 'register_player.html', {
        'players': players,
        'tournaments': tournaments,
        'error': error
    })

def create_match(request):
    tournaments = Tournament.objects.all()
    selected_tournament = None
    tournament_teams = []
    error = None

    # Step 1: load teams for selected tournament
    if request.method == 'GET' and request.GET.get('tournament'):
        tournament_id = request.GET.get('tournament')
        selected_tournament = Tournament.objects.get(tournament_id=tournament_id)
        tournament_teams = Team.objects.filter(tournament=selected_tournament)

    # Step 2: create match using only those teams
    if request.method == 'POST':
        tournament_id = request.POST.get('tournament')
        team1_id = request.POST.get('team1')
        team2_id = request.POST.get('team2')

        selected_tournament = Tournament.objects.get(tournament_id=tournament_id)
        tournament_teams = Team.objects.filter(tournament=selected_tournament)

        if not team1_id or not team2_id:
            error = "Please select both teams."
        elif team1_id == team2_id:
            error = "A team cannot play against itself."
        else:
            team1 = Team.objects.get(team_id=team1_id)
            team2 = Team.objects.get(team_id=team2_id)

            match = Match.objects.create(tournament=selected_tournament)

            TeamMatch.objects.create(team=team1, match=match)
            TeamMatch.objects.create(team=team2, match=match)

            return redirect('home')

    return render(request, 'create_match.html', {
        'tournaments': tournaments,
        'selected_tournament': selected_tournament,
        'tournament_teams': tournament_teams,
        'error': error
    })


def add_result(request):
    matches = Match.objects.all()
    teams = Team.objects.all()

    if request.method == 'POST':
        match_id = request.POST.get('match')
        winner_id = request.POST.get('winner')
        score = request.POST.get('score')

        match = Match.objects.get(match_id=match_id)
        winner = Team.objects.get(team_id=winner_id)

        match.winner_team = winner
        match.score = score
        match.save()

        return redirect('home')

    return render(request, 'add_result.html', {
        'matches': matches,
        'teams': teams
    })

#m3ana
def add_performance(request):
    matches = Match.objects.all()
    players = Player.objects.all()
    heroes = Hero.objects.all()

    if request.method == 'POST':          #user clicks submit
        match_id = request.POST.get('match')
        player_id = request.POST.get('player')
        hero_id = request.POST.get('hero')               #takes input from forms
        kills = request.POST.get('kills')
        assists = request.POST.get('assists')
        deaths = request.POST.get('deaths')
        is_winner = request.POST.get('winner') == 'on'

        match = Match.objects.get(match_id=match_id)
        player = Player.objects.get(player_id=player_id)      #converts id into real objects
        hero = Hero.objects.get(hero_id=hero_id)

        Performance.objects.create(
            match=match,
            player=player,
            hero=hero,                 #main part as saves in database
            kills=kills,
            assists=assists,
            deaths=deaths,
            is_winner=is_winner
        )

        return redirect('home')    #after saving go back home

    return render(request, 'add_performance.html', {
        'matches': matches,
        'players': players,      #render the form page
        'heroes': heroes
    })
#m3ana
def report(request):
    matches = Match.objects.all()
    teams = Team.objects.all()         #gets all matches, teams and tournaments
    tournaments = Tournament.objects.all()

    total_matches = matches.count()      #counts how many matches exist in the system

    best_team = None
    max_wins = -1
    win_data = []

    for team in teams: #loops through every team and count how many won matches
        wins = Match.objects.filter(winner_team=team).count()
        win_data.append({
            'team': team.team_name,      #store each team's name and wins in a list
            'wins': wins
        })

        if wins > max_wins:
            max_wins = wins    #keeping track of the team with the highest wins
            best_team = team.team_name
#best player = player with most kills overall
    best_player = Performance.objects.values('player__username') \
        .annotate(total_kills=Sum('kills')) \
        .order_by('-total_kills') \
        .first()
#best hero = hero used most often
    best_hero = Performance.objects.values('hero__hero_name') \
        .annotate(pick_count=Count('performance_id')) \
        .order_by('-pick_count') \
        .first()

    tournament_formats = []

    for t in tournaments:
        if SingleElimination.objects.filter(tournament=t).exists():
            format_type = "Single Elimination"
        elif RoundRobin.objects.filter(tournament=t).exists():    #this functions provide statistics on tournament format
            format_type = "Round Robin"
        else:
            format_type = "Unknown"

        tournament_formats.append({
            'name': t.name,              #store each tournament name with its format
            'format': format_type
        })

    hero_stats = Performance.objects.values('hero__hero_name').annotate(
        total_picks=Count('performance_id'),   #this function determines how many times a hero was picked and how many of them were wins
        total_wins=Count('performance_id', filter=models.Q(is_winner=True))
    )

    hero_stats = list(hero_stats) #converting to normal python list so it can be modified

    for hero in hero_stats:
        if hero['total_picks'] > 0:    #calculating hero win rates foe each hero
            hero['win_rate'] = round((hero['total_wins'] / hero['total_picks']) * 100, 1) 
        else:
            hero['win_rate'] = 0

    hero_stats = sorted(hero_stats, key=lambda x: (-x['win_rate'], -x['total_picks'])) #sorting heros by win rate (high to low)
                                                                                    #if a tie then highest picks first
    return render(request, 'report.html', {
        'total_matches': total_matches,
        'best_team': best_team,
        'win_data': win_data,          #sending all stats to html
        'best_player': best_player,
        'best_hero': best_hero,
        'tournament_formats': tournament_formats,
        'hero_stats': hero_stats
    })


def rank_history_page(request):
    data = RankHistory.objects.select_related('player').all().order_by('-mmr')

    return render(request, 'rank_history.html', {
        'data': data
    })


def player_accounts_page(request):
    players = Player.objects.all()
    platforms = Platform.objects.all()
    accounts = PlayerAccounts.objects.select_related('player', 'platform').all()

    if request.method == 'POST':
        player_id = request.POST.get('player')
        platform_id = request.POST.get('platform')
        account_username = request.POST.get('account_username')

        player = Player.objects.get(player_id=player_id)
        platform = Platform.objects.get(platform_id=platform_id)

        if not PlayerAccounts.objects.filter(player=player, platform=platform).exists():
            PlayerAccounts.objects.create(
                player=player,
                platform=platform,
                account_username=account_username
            )

        return redirect('player_accounts')

    return render(request, 'player_accounts.html', {
        'players': players,
        'platforms': platforms,
        'accounts': accounts
    })

#m3ana
def rounds_page(request):
    matches = Match.objects.all()
    selected_match = None              #load all matches
    match_teams = []
    rounds = Round.objects.select_related('match', 'winner_team').all().order_by('match_id', 'round_id') #loads rounds

    #user picked a match from dropdown
    if request.method == 'GET' and request.GET.get('match'):    
        match_id = request.GET.get('match')               #get matchid from page
        selected_match = Match.objects.get(match_id=match_id)    #load that match from database
        team_matches = TeamMatch.objects.select_related('team').filter(match=selected_match) #each match has 2 teams
        match_teams = [tm.team for tm in team_matches]             #this fetches the 2 matches and stores them in a list

    # Add round and auto-decide match winner
    if request.method == 'POST': #user clicked submit round winner
        match_id = request.POST.get('match')   #which match
        winner_id = request.POST.get('winner') #which team won this round

        selected_match = Match.objects.get(match_id=match_id)
        winner = Team.objects.get(team_id=winner_id)   #load actual objects

        Round.objects.create(
            match=selected_match,      #saving one round result
            winner_team=winner
        )

        # Count round wins
        rounds_for_match = Round.objects.filter(match=selected_match)

        winner_counts = {}

        for r in rounds_for_match:
            if r.winner_team:
                team_id = r.winner_team.team_id
                if team_id not in winner_counts:
                    winner_counts[team_id] = 1
                else:                             #counting how many rounds each team won
                    winner_counts[team_id] += 1

        # Decide match winner
        if winner_counts:
            winning_team_id = max(winner_counts, key=winner_counts.get)
            winning_team = Team.objects.get(team_id=winning_team_id)
                                                                        #finding team with most wins
            selected_match.winner_team = winning_team    
            selected_match.score = f"{winner_counts[winning_team_id]}-{sum(winner_counts.values()) - winner_counts[winning_team_id]}"
            selected_match.save() #saving match winner and score for example "2-1"

        # ---------------------------------------------------
        # SIMPLE BRACKET AUTO-GENERATION
        # If two completed matches exist in same tournament,
        # create a next-round match between their winners
        # ---------------------------------------------------
        tournament = selected_match.tournament

        finished_matches = Match.objects.filter(
            tournament=tournament,
            winner_team__isnull=False
        ).order_by('match_id')

        # group winners in pairs: (match1 winner vs match2 winner), etc.
        used_pairs = set()

        for i in range(0, len(finished_matches) - 1, 2):
            match_a = finished_matches[i]
            match_b = finished_matches[i + 1]

            if not match_a.winner_team or not match_b.winner_team:
                continue

            team_a = match_a.winner_team
            team_b = match_b.winner_team

            # check if a match between these winners already exists in this tournament
            existing_matches = Match.objects.filter(tournament=tournament)

            already_exists = False
            for m in existing_matches:
                teams_in_match = TeamMatch.objects.filter(match=m).values_list('team_id', flat=True)
                teams_in_match = list(teams_in_match)

                if len(teams_in_match) == 2:
                    if sorted(teams_in_match) == sorted([team_a.team_id, team_b.team_id]):
                        already_exists = True
                        break

            if not already_exists:
                new_match = Match.objects.create(tournament=tournament)

                TeamMatch.objects.create(team=team_a, match=new_match)
                TeamMatch.objects.create(team=team_b, match=new_match)

        return redirect(f'/rounds/?match={match_id}')

    # Display round number per match
    round_data = []
    match_counts = {}

    for r in rounds:
        match_id = r.match.match_id

        if match_id not in match_counts:
            match_counts[match_id] = 1
        else:
            match_counts[match_id] += 1

        round_data.append({
            'round_number': match_counts[match_id],
            'match_id': match_id,
            'winner_team': r.winner_team.team_name if r.winner_team else 'No winner'
        })

    return render(request, 'rounds.html', {
        'matches': matches,
        'selected_match': selected_match,
        'match_teams': match_teams,
        'rounds': round_data
    })
#m3ana
def seed_bracket(request):
    tournaments = Tournament.objects.all()
    message = None

    if request.method == 'POST':
        tournament_id = request.POST.get('tournament')
        tournament = Tournament.objects.get(tournament_id=tournament_id)

        teams = list(Team.objects.filter(tournament=tournament).order_by('team_id'))

        if len(teams) < 2:
            message = "Not enough teams to seed the bracket."
        else:
            # optional: clear old matches for this tournament
            Match.objects.filter(tournament=tournament).delete()

            left = 0
            right = len(teams) - 1

            while left < right:
                match = Match.objects.create( #creating an empty match to add teams afterwards
                    tournament=tournament
                )
                #adding the two teams
                TeamMatch.objects.create(team=teams[left], match=match)
                TeamMatch.objects.create(team=teams[right], match=match)

                left += 1
                right -= 1

            message = "Bracket seeded successfully."

    return render(request, 'seed_bracket.html', {
        'tournaments': tournaments,
        'message': message
    })
#m3ana
def captain_team_registration(request):
    teams = Team.objects.all()
    players = Player.objects.all()          #loading all data for dropdown and preparing erroe and success pages
    tournaments = Tournament.objects.all()
    error = None
    success = None

    if request.method == 'POST':           #only runs registraton logic when user clicks submit
        team_id = request.POST.get('team')
        captain_id = request.POST.get('captain')     #takes the selected values from html form
        tournament_id = request.POST.get('tournament')

        team = Team.objects.get(team_id=team_id)
        captain = Player.objects.get(player_id=captain_id)   #fetching them to access their attributes
        tournament = Tournament.objects.get(tournament_id=tournament_id)

        # captain must be the team's real captain
        if team.team_captain_id != captain.player_id:
            error = "Only the actual team captain can register this team."

        elif captain.clan_id != team.clan_id:
            error = "Captain must belong to the same clan as the team."    

        # optional region lock using captain region vs tournament region
        elif captain.region_id != tournament.region_id:
            error = "Captain region does not match tournament region."

        # prevent registering same team again to another tournament accidentally
        elif team.tournament is not None and team.tournament != tournament:
            error = "This team is already assigned to another tournament."

        else:
            team.tournament = tournament
            team.save()         #assignin the team to the tournament and save change in database
            success = "Team registered successfully."

    return render(request, 'captain_team_registration.html', {
        'teams': teams,
        'players': players,
        'tournaments': tournaments,    #returning to html page
        'error': error,
        'success': success
    })
#m3ana
def generate_next_round(request):
    tournaments = Tournament.objects.all()
    message = None

    if request.method == 'POST':
        tournament_id = request.POST.get('tournament')
        tournament = Tournament.objects.get(tournament_id=tournament_id)

        # all completed matches in this tournament
        finished_matches = Match.objects.filter(
            tournament=tournament,
            winner_team__isnull=False
        ).order_by('match_id')

        winners = [m.winner_team for m in finished_matches] #extracting the winning team from the finished matches

        # remove duplicate teams while keeping order
        unique_winners = []
        seen = set()                  # remove duplicate teams while keeping order
        for team in winners:
            if team and team.team_id not in seen:      # remove duplicate teams while keeping order
                unique_winners.append(team)
                seen.add(team.team_id)

        if len(unique_winners) < 2:      #checks if there are not enough winners
            message = "Not enough completed match winners to generate the next round."
        elif len(unique_winners) == 2: #final
            # final match
            team_a, team_b = unique_winners[0], unique_winners[1]     #otherwise pairs the winners

            already_exists = False
            for m in Match.objects.filter(tournament=tournament): #check existing matches
                team_ids = list(TeamMatch.objects.filter(match=m).values_list('team_id', flat=True)) #get teams in each match
                if len(team_ids) == 2 and sorted(team_ids) == sorted([team_a.team_id, team_b.team_id]):
                    already_exists = True #if same 2 teams already exist, don't create again
                    break

            if not already_exists:
                new_match = Match.objects.create(tournament=tournament)
                TeamMatch.objects.create(team=team_a, match=new_match)
                TeamMatch.objects.create(team=team_b, match=new_match)
                message = f"Final match generated: {team_a.team_name} vs {team_b.team_name}"
            else:
                message = "Final match already exists."

        else:
            # pair winners in order: winner1 vs winner2, winner3 vs winner4... (NORMAL ROUNDS)
            created = 0

            for i in range(0, len(unique_winners) - 1, 2):
                team_a = unique_winners[i]
                team_b = unique_winners[i + 1]

                already_exists = False
                for m in Match.objects.filter(tournament=tournament):
                    team_ids = list(TeamMatch.objects.filter(match=m).values_list('team_id', flat=True)) #avoid creating same match twice
                    if len(team_ids) == 2 and sorted(team_ids) == sorted([team_a.team_id, team_b.team_id]):
                        already_exists = True
                        break

                if not already_exists:
                    new_match = Match.objects.create(tournament=tournament)
                    TeamMatch.objects.create(team=team_a, match=new_match)
                    TeamMatch.objects.create(team=team_b, match=new_match)
                    created += 1

            if created > 0:
                message = f"{created} next-round match(es) generated."
            else:
                message = "No new next-round matches were needed."

    return render(request, 'generate_next_round.html', {
        'tournaments': tournaments,
        'message': message
    })

#m3ana
def tournament_winner_page(request):
    tournaments = Tournament.objects.all()
    selected_tournament = None
    winner = None
    message = None

    if request.method == 'GET' and request.GET.get('tournament'): #only finds a winner when user selects a tournament
        tournament_id = request.GET.get('tournament') #get selected tournament id
        selected_tournament = Tournament.objects.get(tournament_id=tournament_id) #fetch actual tournament object from database
            
        completed_matches = Match.objects.filter(
            tournament=selected_tournament,
            winner_team__isnull=False          #gets all finished matches in the tournament
        ).order_by('match_id')

        # teams that won at least one match
        winners = [m.winner_team for m in completed_matches if m.winner_team]

        # count wins per team
        counts = {}
        for team in winners:
            if team.team_id not in counts:
                counts[team.team_id] = 1
            else:
                counts[team.team_id] += 1  #if team appears twice yhe count becomes 2

        # if only one team remains as latest overall winner in the final stage,
        # simplest rule: last completed match winner is current champion
        if completed_matches.exists():
            winner = completed_matches.last().winner_team #if there are completed matches then whoever won the last won the tournament
        else:
            message = "No completed matches yet." 

    return render(request, 'tournament_winner.html', { #sending data to html
        'tournaments': tournaments,
        'selected_tournament': selected_tournament, 
        'winner': winner,
        'message': message
    })