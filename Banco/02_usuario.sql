-- ============================================================
-- T2: usuários que podem entrar na área restrita do site.
-- Rode DEPOIS do script_PBD_completo.sql. Pode ser rodado mais de uma vez.
-- ============================================================

SET NAMES utf8mb4;

USE `PBD`;

CREATE TABLE IF NOT EXISTS `USUARIO` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nome` VARCHAR(150) NOT NULL,
  `login` VARCHAR(50) NOT NULL,
  `senha_hash` VARCHAR(255) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `login_UNIQUE` (`login` ASC))
ENGINE = InnoDB DEFAULT CHARACTER SET = utf8mb4;

-- Usuário de demonstração. Guardamos só o hash da senha, nunca a senha.
-- INSERT IGNORE: se o login já existir, não faz nada.
INSERT IGNORE INTO `USUARIO` (`nome`, `login`, `senha_hash`) VALUES
('Professor', 'professor', 'scrypt:32768:8:1$Nq7ezIZHKInTaGYc$1dc2db4d00670571f9a23c4ef1a48072d20fda9a4932132798134258101c608b87cfe9d18936b34e5e0d1bdb0c682dc76cb757de964c857b9b9a0e86359df1e5');
