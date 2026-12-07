-- Намеренно последний файл: entrypoint исполняет initdb-скрипты по алфавиту
-- от имени default с пустым паролем, поэтому пароль default задаётся в конце.
-- Тестовый пароль default: default_secret (см. README.md)
ALTER USER default IDENTIFIED WITH sha256_hash BY '6c2d71b83d14b139c5082e5faed3e370126778a3ca6fbf9b41406f6cc8c56ced';
