
   



-- ============================================================
-- KH4004 - Working with Data | Milestone 2
-- Gaming Tournament Database
-- PostgreSQL Implementation
-- ============================================================

-- ============================================================
-- SECTION 1: DDL - CREATE TABLES
-- ============================================================
insert into region( region_id, region name) values
    (1,'africa'),(2,'')(3,'africa')(4,north america)
)

-- Region
CREATE TABLE region (
    region_id   SERIAL PRIMARY KEY,
    region_name VARCHAR(100) NOT NULL
);

-- Clan
CREATE TABLE clan (
    clan_id     SERIAL PRIMARY KEY,
    clan_name   VARCHAR(100) NOT NULL,
    leader_id   INT  -- FK to player; set after player is created (deferred)
);

-- Player
CREATE TABLE player (
    player_id   SERIAL PRIMARY KEY,
    username    VARCHAR(80)  NOT NULL UNIQUE,
    email       VARCHAR(150) NOT NULL UNIQUE,
    region_id   INT NOT NULL REFERENCES region(region_id),
    clan_id     INT REFERENCES clan(clan_id)
);

-- Now set clan.leader_id FK
ALTER TABLE clan
    ADD CONSTRAINT fk_clan_leader
    FOREIGN KEY (leader_id) REFERENCES player(player_id);

-- Shipping Address (extracted for 3NF: ZipCode → City)
CREATE TABLE shipping_address (
    address_id  SERIAL PRIMARY KEY,
    street      VARCHAR(200) NOT NULL,
    city        VARCHAR(100) NOT NULL,
    zipcode     VARCHAR(20)  NOT NULL,
    player_id   INT NOT NULL UNIQUE REFERENCES player(player_id) ON DELETE CASCADE
);

-- Rank History
CREATE TABLE rank_history (
    rank_history_id SERIAL PRIMARY KEY,
    mmr             INT NOT NULL DEFAULT 0,
    player_id       INT NOT NULL REFERENCES player(player_id) ON DELETE CASCADE
);

-- Platform
CREATE TABLE platform (
    platform_id   SERIAL PRIMARY KEY,
    platform_name VARCHAR(80) NOT NULL
);

-- Player Accounts (player ↔️ platform junction)
CREATE TABLE player_accounts (
    account_id          SERIAL PRIMARY KEY,
    account_username    VARCHAR(100) NOT NULL,
    player_id           INT NOT NULL REFERENCES player(player_id) ON DELETE CASCADE,
    platform_id         INT NOT NULL REFERENCES platform(platform_id),
    UNIQUE (player_id, platform_id)
);

-- Hero
CREATE TABLE hero (
    hero_id     SERIAL PRIMARY KEY,
    hero_name   VARCHAR(80) NOT NULL,
    role        VARCHAR(50) NOT NULL
);

-- Tournament
CREATE TABLE tournament (
    tournament_id   SERIAL PRIMARY KEY,
    name            VARCHAR(150) NOT NULL,
    start_date      DATE         NOT NULL,
    prize_pool      NUMERIC(12,2) DEFAULT 0,
    region_id       INT NOT NULL REFERENCES region(region_id)
);

-- Tournament Registration
CREATE TABLE tournament_registration (
    registration_id     SERIAL PRIMARY KEY,
    registration_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    seed_rank           INT,
    player_id           INT NOT NULL REFERENCES player(player_id) ON DELETE CASCADE,
    tournament_id       INT NOT NULL REFERENCES tournament(tournament_id) ON DELETE CASCADE,
    UNIQUE (player_id, tournament_id)
);

-- Team
CREATE TABLE team (
    team_id         SERIAL PRIMARY KEY,
    team_name       VARCHAR(100) NOT NULL,
    team_captain    INT REFERENCES player(player_id),
    tournament_id   INT REFERENCES tournament(tournament_id),
    clan_id         INT REFERENCES clan(clan_id)
);

-- Match
CREATE TABLE match (
    match_id        SERIAL PRIMARY KEY,
    winner_team_id  INT REFERENCES team(team_id),
    score           VARCHAR(20),
    tournament_id   INT NOT NULL REFERENCES tournament(tournament_id) ON DELETE CASCADE
);

-- Team_Match (M:N junction between team and match)
CREATE TABLE team_match (
    team_id     INT NOT NULL REFERENCES team(team_id) ON DELETE CASCADE,
    match_id    INT NOT NULL REFERENCES match(match_id) ON DELETE CASCADE,
    PRIMARY KEY (team_id, match_id)
);

-- Performance (player stats per match)
CREATE TABLE performance (
    performance_id  SERIAL PRIMARY KEY,
    is_winner       BOOLEAN NOT NULL DEFAULT FALSE,
    kills           INT NOT NULL DEFAULT 0,
    assists         INT NOT NULL DEFAULT 0,
    deaths          INT NOT NULL DEFAULT 0,
    player_id       INT NOT NULL REFERENCES player(player_id) ON DELETE CASCADE,
    hero_id         INT NOT NULL REFERENCES hero(hero_id),
    match_id        INT NOT NULL REFERENCES match(match_id) ON DELETE CASCADE
);
DELETE FROM player WHERE player_id = 1;

-- Round (belongs to a match)
CREATE TABLE round (
    round_id    SERIAL PRIMARY KEY,
    match_id    INT NOT NULL REFERENCES match(match_id) ON DELETE CASCADE
);

-- Single Elimination (tournament format subtype)
CREATE TABLE single_elimination (
    tournament_id   INT PRIMARY KEY REFERENCES tournament(tournament_id) ON DELETE CASCADE,
    bracket_size    INT NOT NULL,
    seeding_rules   VARCHAR(200)
);

-- Round Robin (tournament format subtype)
CREATE TABLE round_robin (
    tournament_id   INT PRIMARY KEY REFERENCES tournament(tournament_id) ON DELETE CASCADE,
    group_stages    INT NOT NULL,
    point_systems   VARCHAR(200)
);


-- ============================================================
-- SECTION 2: DML - INSERT DATA
-- ============================================================

-- Regions
INSERT INTO region (region_name) VALUES
    ('North America'),
    ('Europe'),
    ('Middle East & Africa'),
    ('Asia Pacific'),
    ('South America');

-- Clans (leader_id set later via UPDATE)
INSERT INTO clan (clan_name) VALUES
    ('Shadow Wolves'),
    ('Iron Fists'),
    ('Neon Eagles'),
    ('Desert Storm'),
    ('Arctic Foxes');

-- Players
INSERT INTO player (username, email, region_id, clan_id) VALUES
    ('pharaoh99',      'pharaoh99@mail.com',    3, 4),
    ('nighthawkX',     'nighthawk@mail.com',    1, 1),
    ('zeusGG',         'zeusgg@mail.com',       2, 2),
    ('sakura_k',       'sakurak@mail.com',      4, 3),
    ('el_capitan',     'elcap@mail.com',        5, 5),
    ('stormbreaker',   'storm@mail.com',        1, 1),
    ('dune_rider',     'dune@mail.com',         3, 4),
    ('frostbyte',      'frost@mail.com',        4, 5),
    ('viperX',         'viperx@mail.com',       2, 2),
    ('oogway',         'oogway@mail.com',       3, 4),
    ('blaze_runner',   'blaze@mail.com',        1, 1),
    ('shadow_one',     'shadow1@mail.com',      3, 4),
    ('lasershot',      'laser@mail.com',        2, 3),
    ('quickdraw',      'quick@mail.com',        4, 3),
    ('thunderclap',    'thunder@mail.com',      5, 5);

-- Set clan leaders
UPDATE clan SET leader_id = 2  WHERE clan_id = 1; -- nighthawkX leads Shadow Wolves
UPDATE clan SET leader_id = 3  WHERE clan_id = 2; -- zeusGG leads Iron Fists
UPDATE clan SET leader_id = 4  WHERE clan_id = 3; -- sakura_k leads Neon Eagles
UPDATE clan SET leader_id = 1  WHERE clan_id = 4; -- pharaoh99 leads Desert Storm
UPDATE clan SET leader_id = 5  WHERE clan_id = 5; -- el_capitan leads Arctic Foxes

-- Shipping Addresses
INSERT INTO shipping_address (street, city, zipcode, player_id) VALUES
    ('12 Nile St',         'Cairo',          '11511', 1),
    ('88 Oak Ave',         'New York',       '10001', 2),
    ('5 Rue de la Paix',   'Paris',          '75001', 3),
    ('3-1 Shibuya',        'Tokyo',          '150-0002', 4),
    ('Av. Corrientes 500', 'Buenos Aires',   'C1043', 5),
    ('77 Liberty Blvd',    'Chicago',        '60601', 6),
    ('9 Zamalek Sq',       'Cairo',          '11211', 7),
    ('21 Sakura Lane',     'Osaka',          '530-0001', 8),
    ('10 Alexanderplatz',  'Berlin',         '10178', 9),
    ('14 Katameya Blvd',   'New Cairo',      '11835', 10),
    ('99 Sunset Strip',    'Los Angeles',    '90028', 11),
    ('6 October City Rd',  'Cairo',          '12566', 12),
    ('18 Via Roma',        'Milan',          '20121', 13),
    ('2 Sukhumvit Rd',     'Bangkok',        '10110', 14),
    ('50 Copacabana Ave',  'Rio de Janeiro', '22070', 15);

-- Rank History
INSERT INTO rank_history (mmr, player_id) VALUES
    (2800, 1), (3100, 2), (2950, 3), (3400, 4), (2600, 5),
    (3050, 6), (2750, 7), (3200, 8), (2900, 9), (3350, 10),
    (2700, 11),(2850, 12),(3000, 13),(3150, 14),(2650, 15);

-- Platforms
INSERT INTO platform (platform_name) VALUES
    ('PC'), ('PlayStation 5'), ('Xbox Series X'), ('Nintendo Switch'), ('Mobile');

-- Player Accounts
INSERT INTO player_accounts (account_username, player_id, platform_id) VALUES
    ('pharaoh_pc',    1,  1), ('pharaoh_ps',   1,  2),
    ('hawk_pc',       2,  1), ('hawk_xbox',    2,  3),
    ('zeus_pc',       3,  1),
    ('sakura_switch', 4,  4), ('sakura_pc',    4,  1),
    ('capitan_ps',    5,  2),
    ('storm_pc',      6,  1), ('storm_xbox',   6,  3),
    ('dune_mobile',   7,  5), ('dune_pc',      7,  1),
    ('frost_pc',      8,  1),
    ('viper_xbox',    9,  3),
    ('oogway_pc',     10, 1), ('oogway_ps',    10, 2);

-- Heroes
INSERT INTO hero (hero_name, role) VALUES
    ('Aether',    'Tank'),
    ('Blade',     'Assassin'),
    ('Celeste',   'Support'),
    ('Drake',     'Marksman'),
    ('Ember',     'Mage'),
    ('Fenrir',    'Fighter'),
    ('Gaia',      'Support'),
    ('Havoc',     'Tank'),
    ('Iris',      'Mage'),
    ('Jackal',    'Assassin');

-- Tournaments
INSERT INTO tournament (name, start_date, prize_pool, region_id) VALUES
    ('MENA Open 2026',          '2026-02-01', 50000.00,  3),
    ('NA Championship Spring',  '2026-03-01', 100000.00, 1),
    ('EU Masters',              '2026-03-15', 75000.00,  2),
    ('APAC Invitational',       '2026-04-01', 60000.00,  4),
    ('Global Clash 2026',       '2026-05-01', 250000.00, 1);

-- Tournament Registrations
INSERT INTO tournament_registration (registration_date, seed_rank, player_id, tournament_id) VALUES
    ('2026-01-10', 1,  1,  1), ('2026-01-11', 2,  7,  1), ('2026-01-12', 3,  10, 1),
    ('2026-01-15', 1,  2,  2), ('2026-01-16', 2,  6,  2), ('2026-01-17', 3,  11, 2),
    ('2026-01-20', 1,  3,  3), ('2026-01-21', 2,  9,  3), ('2026-01-22', 3,  13, 3),
    ('2026-01-25', 1,  4,  4), ('2026-01-26', 2,  8,  4), ('2026-01-27', 3,  14, 4),
    ('2026-02-01', 1,  1,  5), ('2026-02-02', 2,  2,  5), ('2026-02-03', 3,  3,  5),
    ('2026-02-04', 4,  4,  5), ('2026-02-05', 5,  5,  5);

-- Teams
INSERT INTO team (team_name, team_captain, tournament_id, clan_id) VALUES
    ('Desert Vipers',   1,  1, 4),
    ('NA Titans',       2,  2, 1),
    ('EU Legends',      3,  3, 2),
    ('APAC Dragons',    4,  4, 3),
    ('Global Wolves',   2,  5, 1),
    ('Global Eagles',   4,  5, 3),
    ('Global Storm',    1,  5, 4),
    ('Global Frost',    8,  5, 5);

-- Matches
INSERT INTO match (winner_team_id, score, tournament_id) VALUES
    (1,  '2-1', 1),
    (2,  '2-0', 2),
    (3,  '2-1', 3),
    (4,  '2-0', 4),
    (5,  '2-1', 5),
    (6,  '2-0', 5),
    (NULL,'1-1', 5),  -- Draw/ongoing
    (5,  '2-1', 5);

-- Team Match (who played in which match)
INSERT INTO team_match (team_id, match_id) VALUES
    (1, 1), (2, 1),
    (2, 2), (3, 2),
    (3, 3), (4, 3),
    (4, 4), (1, 4),
    (5, 5), (6, 5),
    (6, 6), (7, 6),
    (7, 7), (8, 7),
    (5, 8), (8, 8);

-- Performances
INSERT INTO performance (is_winner, kills, assists, deaths, player_id, hero_id, match_id) VALUES
    (TRUE,  12, 5, 2, 1,  2, 1),
    (FALSE, 6,  3, 8, 7,  1, 1),
    (TRUE,  15, 3, 1, 2,  4, 2),
    (FALSE, 4,  7, 9, 3,  5, 2),
    (TRUE,  10, 6, 3, 3,  6, 3),
    (FALSE, 5,  2, 7, 4,  7, 3),
    (TRUE,  18, 2, 0, 4,  2, 4),
    (FALSE, 3,  4, 11,1,  3, 4),
    (TRUE,  9,  8, 4, 2,  9, 5),
    (FALSE, 7,  3, 6, 4,  8, 5),
    (TRUE,  11, 5, 3, 6,  1, 6),
    (FALSE, 6,  2, 7, 8,  4, 6),
    (TRUE,  8,  9, 5, 10, 6, 7),
    (FALSE, 7,  4, 6, 1,  2, 7),
    (TRUE,  14, 4, 2, 2,  5, 8),
    (FALSE, 5,  6, 8, 8,  3, 8);

-- Rounds
INSERT INTO round (match_id) VALUES
    (1),(1),(1),
    (2),(2),
    (3),(3),(3),
    (4),(4),
    (5),(5),(5),
    (6),(6),
    (7),(7),
    (8),(8),(8);

-- Tournament Formats
INSERT INTO single_elimination (tournament_id, bracket_size, seeding_rules) VALUES
    (1, 8,  'Seeded by MMR'),
    (2, 16, 'Open draw'),
    (4, 8,  'Regional seeding');

INSERT INTO round_robin (tournament_id, group_stages, point_systems) VALUES
    (3, 2, '3pts win / 1pt draw / 0pts loss'),
    (5, 4, '3pts win / 0pts loss');


-- ============================================================
-- SECTION 3: DML - UPDATE & SELECT SAMPLES
-- ============================================================

-- UPDATE: Boost MMR of tournament winners
UPDATE rank_history
SET mmr = mmr + 200
WHERE player_id IN (
    SELECT team_captain FROM team WHERE team_id = 5
);

-- UPDATE: Fix a player email
UPDATE player
SET email = 'pharaoh2026@mail.com'
WHERE username = 'pharaoh99';

-- Basic SELECT
SELECT p.username, p.email, r.region_name
FROM player p
JOIN region r ON p.region_id = r.region_id
ORDER BY r.region_name;


-- ============================================================
-- SECTION 4: COMPLEX QUERIES (5 required)
-- ============================================================

-- Q1: Top performers per match (JOIN + condition + ORDER)
SELECT
    p.username,
    h.hero_name,
    h.role,
    pf.kills,
    pf.assists,
    pf.deaths,
    pf.match_id,
    pf.is_winner
FROM performance pf
JOIN player p  ON pf.player_id = p.player_id
JOIN hero   h  ON pf.hero_id   = h.hero_id
WHERE pf.kills > 10
ORDER BY pf.kills DESC;

-- Q2: Players and their clan + region (multi-join)
SELECT
    p.username,
    c.clan_name,
    r.region_name,
    rh.mmr
FROM player p
JOIN clan        c  ON p.clan_id   = c.clan_id
JOIN region      r  ON p.region_id = r.region_id
JOIN rank_history rh ON rh.player_id = p.player_id
ORDER BY rh.mmr DESC;

-- Q3: Tournaments with their format type and prize pool
SELECT
    t.name AS tournament_name,
    t.start_date,
    t.prize_pool,
    r.region_name,
    CASE
        WHEN se.tournament_id IS NOT NULL THEN 'Single Elimination'
        WHEN rr.tournament_id IS NOT NULL THEN 'Round Robin'
        ELSE 'Unknown'
    END AS format
FROM tournament t
JOIN region r ON t.region_id = r.region_id
LEFT JOIN single_elimination se ON se.tournament_id = t.tournament_id
LEFT JOIN round_robin        rr ON rr.tournament_id = t.tournament_id
ORDER BY t.prize_pool DESC;

-- Q4: Players registered in a tournament with their seed rank (JOIN + filter)
SELECT
    p.username,
    tr.seed_rank,
    t.name AS tournament,
    tr.registration_date
FROM tournament_registration tr
JOIN player     p ON tr.player_id     = p.player_id
JOIN tournament t ON tr.tournament_id = t.tournament_id
WHERE t.name = 'Global Clash 2026'
ORDER BY tr.seed_rank;

-- Q5: Match results with team names and round counts (JOIN + subquery + filter)
SELECT
    m.match_id,
    t.name  AS tournament,
    tw.team_name AS winner,
    m.score,
    (SELECT COUNT(*) FROM round rd WHERE rd.match_id = m.match_id) AS rounds_played
FROM match m
JOIN tournament t         ON m.tournament_id   = t.tournament_id
LEFT JOIN team tw         ON m.winner_team_id  = tw.team_id
WHERE m.winner_team_id IS NOT NULL
ORDER BY m.match_id;


-- ============================================================
-- SECTION 5: AGGREGATE QUERIES (3 required)
-- ============================================================

-- A1: Average MMR per region
SELECT
    r.region_name,
    ROUND(AVG(rh.mmr), 0) AS avg_mmr,
    COUNT(p.player_id)    AS player_count
FROM rank_history rh
JOIN player p ON rh.player_id = p.player_id
JOIN region r ON p.region_id  = r.region_id
GROUP BY r.region_name
ORDER BY avg_mmr DESC;

SELECT
    t.team_name,
    SUM(pf.kilss)
    Sum(pf.deaths)
From  team t
Join performance pf ON   t.performance_id = t.team_id
GROUP BY t.team_name    





-- A2: Total kills, deaths, assists per hero across all matches
SELECT
    h.hero_name,
    h.role,
    SUM(pf.kills)   AS total_kills,
    SUM(pf.deaths)  AS total_deaths,
    SUM(pf.assists) AS total_assists,
    COUNT(*)        AS times_picked
FROM performance pf
JOIN hero h ON pf.hero_id = h.hero_id
GROUP BY h.hero_name, h.role
ORDER BY total_kills DESC;

-- A3: Total prize pool and number of tournaments per region
SELECT
    r.region_name,
    COUNT(t.tournament_id)   AS tournaments_hosted,
    SUM(t.prize_pool)        AS total_prize_pool,
    AVG(t.prize_pool)        AS avg_prize_pool
FROM tournament t
JOIN region r ON t.region_id = r.region_id
GROUP BY r.region_name
HAVING COUNT(t.tournament_id) >= 1
ORDER BY total_prize_pool DESC;


-- ============================================================
-- SECTION 6: TRIGGER
-- ============================================================

-- Trigger: Automatically update a player's MMR in rank_history
-- when they win a match (is_winner = TRUE in performance table)
-- Awards +50 MMR per win recorded.

CREATE OR REPLACE FUNCTION fn_update_mmr_on_win()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.is_winner = TRUE THEN
        UPDATE rank_history
        SET mmr = mmr + 50
        WHERE player_id = NEW.player_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_mmr_on_win ON performance;

CREATE TRIGGER trg_mmr_on_win
AFTER INSERT ON performance
FOR EACH ROW
EXECUTE FUNCTION fn_update_mmr_on_win();

-- ============================================================
-- END OF SCRIPT
-- ============================================================

