CREATE SETTINGS PROFILE IF NOT EXISTS analyst_profile
SETTINGS
    readonly = 1,
    max_memory_usage = 2000000000,
    max_execution_time = 30;

-- пользователь analyst_ro
-- тестовый пароль: analyst_secret
CREATE USER IF NOT EXISTS analyst_ro
IDENTIFIED WITH sha256_hash BY '4cc98044781f5623138c2b85e7928a29dbe1de262b950da8985d900f325e5f77'
SETTINGS PROFILE 'analyst_profile';

GRANT SELECT ON default.events TO analyst_ro;

-- квота для analyst_ro
CREATE QUOTA IF NOT EXISTS analyst_quota
FOR INTERVAL 1 hour MAX queries 100
TO analyst_ro;
