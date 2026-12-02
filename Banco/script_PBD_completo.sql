-- ============================================================
-- PBD - SCRIPT COMPLETO
-- CRIAÇÃO DO MODELO FÍSICO + CARGA DE DADOS
-- ============================================================
-- MySQL Workbench Forward Engineering

SET NAMES utf8mb4;

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='TRADITIONAL,ALLOW_INVALID_DATES';

-- -----------------------------------------------------
-- Schema PBD
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `PBD` DEFAULT CHARACTER SET utf8 ;
USE `PBD` ;

-- -----------------------------------------------------
-- Tabela `ALUNO`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`ALUNO` (
  `rga` CHAR(14) NOT NULL,
  `nome` VARCHAR(150) NOT NULL,
  `sexo` VARCHAR(45) NOT NULL,
  `cpf` CHAR(11) NOT NULL,
  PRIMARY KEY (`rga`),
  UNIQUE INDEX `cpf_UNIQUE` (`cpf` ASC))
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `UNIDADE_ACADEMICA`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`UNIDADE_ACADEMICA` (
  `sigla` VARCHAR(45) NOT NULL,
  `nome` VARCHAR(150) NOT NULL,
  PRIMARY KEY (`sigla`))
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `SERVIDOR`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`SERVIDOR` (
  `siape` CHAR(7) NOT NULL,
  `categoria` VARCHAR(45) NOT NULL,
  `nome` VARCHAR(150) NOT NULL,
  `sexo` VARCHAR(45) NOT NULL,
  `UNIDADE_ACADEMICA_sigla` VARCHAR(45) NOT NULL,
  PRIMARY KEY (`siape`),
  INDEX `fk_SERVIDOR_UNIDADE ACADEMICA1_idx` (`UNIDADE_ACADEMICA_sigla` ASC),
  CONSTRAINT `fk_SERVIDOR_UNIDADE ACADEMICA1`
    FOREIGN KEY (`UNIDADE_ACADEMICA_sigla`)
    REFERENCES `PBD`.`UNIDADE_ACADEMICA` (`sigla`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `ODS`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`ODS` (
  `id` TINYINT(1) NOT NULL,
  `descricao` VARCHAR(200) NOT NULL,
  PRIMARY KEY (`id`))
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `PROJETO`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`PROJETO` (
  `numero_processo` VARCHAR(100) NOT NULL,
  `titulo` VARCHAR(5000) NOT NULL,
  `data_inicio` DATE NOT NULL,
  `data_termino` DATE NULL,
  `situacao` VARCHAR(45) NOT NULL,
  `area` VARCHAR(45) NOT NULL,
  `local` VARCHAR(200) NOT NULL,
  `relevancia_regional` TINYINT(1) NOT NULL,
  `it` TINYINT(1) NOT NULL,
  `mpf` TINYINT(1) NOT NULL,
  `tipo` VARCHAR(45) NOT NULL,
  `ocorrencia` VARCHAR(100) NOT NULL,
  `SERVIDOR_siape` CHAR(7) NOT NULL,
  `UNIDADE_ACADEMICA_sigla` VARCHAR(45) NOT NULL,
  `bolsa_coordena` TINYINT(1) NOT NULL,
  PRIMARY KEY (`numero_processo`),
  INDEX `fk_PROJETO_SERVIDOR1_idx` (`SERVIDOR_siape` ASC),
  INDEX `fk_PROJETO_UNIDADE ACADEMICA1_idx` (`UNIDADE_ACADEMICA_sigla` ASC),
  CONSTRAINT `fk_PROJETO_SERVIDOR1`
    FOREIGN KEY (`SERVIDOR_siape`)
    REFERENCES `PBD`.`SERVIDOR` (`siape`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION,
  CONSTRAINT `fk_PROJETO_UNIDADE ACADEMICA1`
    FOREIGN KEY (`UNIDADE_ACADEMICA_sigla`)
    REFERENCES `PBD`.`UNIDADE_ACADEMICA` (`sigla`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `ODS_has_PROJETO`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`ODS_has_PROJETO` (
  `ODS_id` TINYINT(1) NOT NULL,
  `PROJETO_numero_processo` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`ODS_id`, `PROJETO_numero_processo`),
  INDEX `fk_ODS_has_PROJETO_PROJETO1_idx` (`PROJETO_numero_processo` ASC),
  INDEX `fk_ODS_has_PROJETO_ODS1_idx` (`ODS_id` ASC),
  CONSTRAINT `fk_ODS_has_PROJETO_ODS1`
    FOREIGN KEY (`ODS_id`)
    REFERENCES `PBD`.`ODS` (`id`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION,
  CONSTRAINT `fk_ODS_has_PROJETO_PROJETO1`
    FOREIGN KEY (`PROJETO_numero_processo`)
    REFERENCES `PBD`.`PROJETO` (`numero_processo`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `ALUNO_has_PROJETO`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`ALUNO_has_PROJETO` (
  `ALUNO_rga` CHAR(14) NOT NULL,
  `PROJETO_numero_processo` VARCHAR(100) NOT NULL,
  `bolsa` TINYINT(1) NOT NULL,
  PRIMARY KEY (`ALUNO_rga`, `PROJETO_numero_processo`),
  INDEX `fk_ALUNO_has_PROJETO_PROJETO1_idx` (`PROJETO_numero_processo` ASC),
  INDEX `fk_ALUNO_has_PROJETO_ALUNO1_idx` (`ALUNO_rga` ASC),
  CONSTRAINT `fk_ALUNO_has_PROJETO_ALUNO1`
    FOREIGN KEY (`ALUNO_rga`)
    REFERENCES `PBD`.`ALUNO` (`rga`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION,
  CONSTRAINT `fk_ALUNO_has_PROJETO_PROJETO1`
    FOREIGN KEY (`PROJETO_numero_processo`)
    REFERENCES `PBD`.`PROJETO` (`numero_processo`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `SERVIDOR_has_PROJETO`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`SERVIDOR_has_PROJETO` (
  `SERVIDOR_siape` CHAR(7) NOT NULL,
  `PROJETO_numero_processo` VARCHAR(100) NOT NULL,
  `bolsa` TINYINT(1) NOT NULL,
  PRIMARY KEY (`SERVIDOR_siape`, `PROJETO_numero_processo`),
  INDEX `fk_SERVIDOR_has_PROJETO_PROJETO1_idx` (`PROJETO_numero_processo` ASC),
  INDEX `fk_SERVIDOR_has_PROJETO_SERVIDOR1_idx` (`SERVIDOR_siape` ASC),
  CONSTRAINT `fk_SERVIDOR_has_PROJETO_SERVIDOR1`
    FOREIGN KEY (`SERVIDOR_siape`)
    REFERENCES `PBD`.`SERVIDOR` (`siape`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION,
  CONSTRAINT `fk_SERVIDOR_has_PROJETO_PROJETO1`
    FOREIGN KEY (`PROJETO_numero_processo`)
    REFERENCES `PBD`.`PROJETO` (`numero_processo`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `PROJETO_SUB_AREA`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`PROJETO_SUB_AREA` (
  `sub_area` VARCHAR(100) NOT NULL,
  `PROJETO_numero_processo` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`sub_area`, `PROJETO_numero_processo`),
  INDEX `fk_PROJETO_SUB_AREA_PROJETO1_idx` (`PROJETO_numero_processo` ASC),
  CONSTRAINT `fk_PROJETO_SUB_AREA_PROJETO1`
    FOREIGN KEY (`PROJETO_numero_processo`)
    REFERENCES `PBD`.`PROJETO` (`numero_processo`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `PROJETO_FINANCIADOR`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`PROJETO_FINANCIADOR` (
  `financiador` VARCHAR(100) NOT NULL,
  `PROJETO_numero_processo` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`financiador`, `PROJETO_numero_processo`),
  INDEX `fk_PROJETO_FINANCIADOR_PROJETO1_idx` (`PROJETO_numero_processo` ASC),
  CONSTRAINT `fk_PROJETO_FINANCIADOR_PROJETO1`
    FOREIGN KEY (`PROJETO_numero_processo`)
    REFERENCES `PBD`.`PROJETO` (`numero_processo`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Tabela `PROJETO_PALAVRA_CHAVE`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `PBD`.`PROJETO_PALAVRA_CHAVE` (
  `palavra_chave` VARCHAR(45) NOT NULL,
  `PROJETO_numero_processo` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`palavra_chave`, `PROJETO_numero_processo`),
  INDEX `fk_PROJETO_PALAVRA_CHAVE_PROJETO1_idx` (`PROJETO_numero_processo` ASC),
  CONSTRAINT `fk_PROJETO_PALAVRA_CHAVE_PROJETO1`
    FOREIGN KEY (`PROJETO_numero_processo`)
    REFERENCES `PBD`.`PROJETO` (`numero_processo`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;

-- ============================================================
-- INÍCIO DA CARGA DE DADOS
-- ============================================================

USE `PBD`;

SET NAMES utf8mb4;

START TRANSACTION;

-- ============================================================
-- 1. UNIDADE_ACADEMICA
-- ============================================================

INSERT INTO `UNIDADE_ACADEMICA`
(`sigla`, `nome`) VALUES
('FAED',  'Faculdade de Educação'),
('FCS',   'Faculdade de Ciências da Saúde'),
('FACE',  'Faculdade de Administração, Ciências Contábeis e Economia'),
('FADIR', 'Faculdade de Direito e Relações Internacionais'),
('FCA',   'Faculdade de Ciências Agrárias'),
('FAEN',  'Faculdade de Engenharia'),
('FCH',   'Faculdade de Ciências Humanas');


-- ============================================================
-- 2. ODS 
-- ============================================================

INSERT INTO `ODS`
(`id`, `descricao`) VALUES
(1,  'Erradicação da pobreza'),
(2,  'Fome zero e agricultura sustentável'),
(3,  'Saúde e bem-estar'),
(4,  'Educação de qualidade'),
(10, 'Redução das desigualdades'),
(11, 'Cidades e comunidades sustentáveis'),
(16, 'Paz, justiça e instituições eficazes'),
(17, 'Parcerias e meios de implementação');


-- ============================================================
-- 3. ALUNO 
-- ============================================================

INSERT INTO `ALUNO`
(`rga`, `nome`, `sexo`, `cpf`) VALUES
('20260000000001', 'Ana Beatriz Martins',     'F', '90000000001'),
('20260000000002', 'Lucas Henrique Souza',    'M', '90000000002'),
('20260000000003', 'Mariana Alves Costa',     'F', '90000000003'),
('20260000000004', 'Gabriel Oliveira Lima',   'M', '90000000004'),
('20260000000005', 'Júlia Fernanda Santos',   'F', '90000000005'),
('20260000000006', 'Pedro Augusto Ferreira',  'M', '90000000006'),
('20260000000007', 'Beatriz Caroline Mendes', 'F', '90000000007'),
('20260000000008', 'João Vitor Rodrigues',    'M', '90000000008'),
('20260000000009', 'Larissa Gabriela Silva',  'F', '90000000009'),
('20260000000010', 'Matheus Gabriel Pereira', 'M', '90000000010'),
('20260000000011', 'Camila Vitória Almeida',  'F', '90000000011'),
('20260000000012', 'Rafael Eduardo Martins',  'M', '90000000012'),
('20260000000013', 'Isabela Cristina Rocha',  'F', '90000000013'),
('20260000000014', 'Thiago Henrique Barbosa', 'M', '90000000014');


-- ============================================================
-- 4. SERVIDOR 
-- 7 coordenadores + 5 colaboradores fictícios
-- ============================================================

INSERT INTO `SERVIDOR`
(`siape`, `categoria`, `nome`, `sexo`, `UNIDADE_ACADEMICA_sigla`) VALUES
('0000001', 'Docente',                'Alessandra Cristina Furtado',   'F', 'FAED'),
('0000002', 'Docente',                'Fábio Juliano Negrão',          'M', 'FCS'),
('0000003', 'Docente',                'Glenda de Almeida Soprane',     'F', 'FACE'),
('0000004', 'Docente',                'Alfa Oumar Diallo',             'M', 'FADIR'),
('0000005', 'Docente',                'Patrik Luiz Pastori',           'M', 'FCA'),
('0000006', 'Docente',                'Eliana Janet Sanjinez Argandoña','F', 'FAEN'),
('0000007', 'Docente',                'Edvaldo Cesar Moretti',          'M', 'FCH'),
('9000001', 'Técnico-Administrativo', 'Ricardo Almeida Torres',         'M', 'FAED'),
('9000002', 'Docente',                'Fernanda Cristina Oliveira',     'F', 'FCS'),
('9000003', 'Docente',                'Marcelo Henrique Souza',         'M', 'FACE'),
('9000004', 'Docente',                'Juliana Martins Ribeiro',         'F', 'FCA'),
('9000005', 'Técnico-Administrativo', 'André Luiz Carvalho',            'M', 'FCH');


-- ============================================================
-- 5. PROJETO
-- SIM = 1 | NÃO = 0
-- ============================================================

INSERT INTO `PROJETO`
(`numero_processo`, `titulo`, `data_inicio`, `data_termino`, `situacao`,
 `area`, `local`, `relevancia_regional`, `it`, `mpf`, `tipo`,
 `ocorrencia`, `SERVIDOR_siape`, `UNIDADE_ACADEMICA_sigla`,
 `bolsa_coordena`) VALUES

('PBD-2026-001',
 'Inventário de fontes documentais: um estudo sobre a formação e a profissão docente no município de Dourados/MS e região (1959-1996)',
 '2009-07-01',
 '2028-08-31',
 'Em andamento',
 'Educação',
 'Arquivos Públicos de Mato Grosso e Mato Grosso do Sul, Arquivos Escolares, Centro de Documentação, Secretarias da Educação, Arquivos Pessoais, entre outros.',
 1, 1, 0, 'Pesquisa', '09/10/2024',
 '0000001', 'FAED', 1),

('PBD-2026-002',
 'Estudo multicêntrico da história natural do novo Coronavírus SARS-CoV-2 no Brasil (REBRACOVID)',
 '2020-06-04',
 '2023-12-31',
 'Deve relatório',
 'Ciências Biológicas',
 'Dourados',
 1, 1, 0, 'Pesquisa', '26/09/2024',
 '0000002', 'FCS', 1),

('PBD-2026-003',
 'ACCOUNTABILITY COMO ESTRATÉGIA LEGITIMADORA: UM ESTUDO EM ORGANIZAÇÕES NÃO GOVERNAMENTAIS BRASILEIRAS',
 '2023-04-01',
 '2024-03-31',
 'Concluído',
 'Ciências Sociais Aplicadas',
 'Não informado',
 1, 0, 0, 'Pesquisa', '24/09/2024',
 '0000003', 'FACE', 1),

('PBD-2026-004',
 'A ONU, suas Agências e o Racismo Institucional',
 '2023-08-08',
 '2025-07-30',
 'Deve relatório',
 'Ciências Humanas',
 'UFGD',
 1, 0, 0, 'Pesquisa', '21/01/2026',
 '0000004', 'FADIR', 1),

('PBD-2026-005',
 'INOVAÇÕES PARA O MONITORAMENTO DE PRAGAS E PROSPECÇÃO DE INIMIGOS NATURAIS NO ALGODOEIRO',
 '2023-03-13',
 '2025-02-28',
 'Deve relatório',
 'Ciências Agrárias',
 'UFGD',
 1, 1, 0, 'Pesquisa', '21/01/2026',
 '0000005', 'FCA', 1),

('PBD-2026-006',
 'Produto biotecnológico em pó com bioativos microencapsulados de pequi para enriquecimento e agregação de valor',
 '2022-09-19',
 '2024-09-19',
 'Em andamento',
 'Ciências Agrárias',
 'UFGD',
 1, 1, 0, 'Pesquisa', 'Não informado',
 '0000006', 'FAEN', 1),

('PBD-2026-007',
 'MULHERES NAS PRATICAS TURISTICAS E A PRODUÇÃO DE TERRITÓRIOS SOCIOAMBIENTAIS SUSTENTÁVEIS',
 '2024-11-30',
 '2027-09-30',
 'Em andamento',
 'Ciências Humanas',
 'UFGD e UBA (Argentina)',
 1, 0, 0, 'Pesquisa', 'Não informado',
 '0000007', 'FCH', 1);


-- ============================================================
-- 6. PROJETO_SUB_AREA 
-- ============================================================

INSERT INTO `PROJETO_SUB_AREA`
(`sub_area`, `PROJETO_numero_processo`) VALUES
('História da Educação',    'PBD-2026-001'),
('Microbiologia Médica',    'PBD-2026-002'),
('Ciências Contábeis',      'PBD-2026-003'),
('História',                'PBD-2026-004'),
('Entomologia Agrícola',    'PBD-2026-005'),
('Tecnologia de Alimentos', 'PBD-2026-006'),
('Geografia Humana',        'PBD-2026-007');


-- ============================================================
-- 7. PROJETO_FINANCIADOR 
-- ============================================================

INSERT INTO `PROJETO_FINANCIADOR`
(`financiador`, `PROJETO_numero_processo`) VALUES
('FUNDECT', 'PBD-2026-006'),
('Capes',   'PBD-2026-007');


-- ============================================================
-- 8. PROJETO_PALAVRA_CHAVE 
-- ============================================================

INSERT INTO `PROJETO_PALAVRA_CHAVE`
(`palavra_chave`, `PROJETO_numero_processo`) VALUES
('Fontes Documentais',                   'PBD-2026-001'),
('Formação de Professores',              'PBD-2026-001'),
('Profissão Docente',                    'PBD-2026-001'),

('COVID-19',                             'PBD-2026-002'),
('História Natural das Doenças',         'PBD-2026-002'),
('Estudos Multicêntricos',               'PBD-2026-002'),

('Accountability',                       'PBD-2026-003'),
('ONGs',                                 'PBD-2026-003'),
('Doações',                              'PBD-2026-003'),

('Relações Raciais',                     'PBD-2026-004'),
('Racismo Institucional',                'PBD-2026-004'),
('ONU',                                  'PBD-2026-004'),

('Armadilhas inteligentes',              'PBD-2026-005'),
('Anthonomus grandis',                   'PBD-2026-005'),
('Spodoptera frugiperda',                'PBD-2026-005'),

('Agregação de valor de frutos nativos', 'PBD-2026-006'),
('Compostos bioativos',                  'PBD-2026-006'),
('Caryocar brasiliense',                 'PBD-2026-006'),
('iogurte instantâneo',                  'PBD-2026-006'),
('atomização',                           'PBD-2026-006'),

('Território',                           'PBD-2026-007'),
('povos indígenas',                      'PBD-2026-007'),
('turismo',                              'PBD-2026-007'),
('sustentabilidade',                     'PBD-2026-007');


-- ============================================================
-- 9. ODS_has_PROJETO (12)
-- ============================================================

INSERT INTO `ODS_has_PROJETO`
(`ODS_id`, `PROJETO_numero_processo`) VALUES
(3,  'PBD-2026-002'),

(1,  'PBD-2026-003'),
(3,  'PBD-2026-003'),
(4,  'PBD-2026-003'),
(10, 'PBD-2026-003'),
(11, 'PBD-2026-003'),
(16, 'PBD-2026-003'),
(17, 'PBD-2026-003'),

(16, 'PBD-2026-004'),
(2,  'PBD-2026-005'),
(2,  'PBD-2026-006'),
(11, 'PBD-2026-007');


-- ============================================================
-- 10. ALUNO_has_PROJETO
-- bolsa: 1 = SIM | 0 = NÃO
-- ============================================================

INSERT INTO `ALUNO_has_PROJETO`
(`ALUNO_rga`, `PROJETO_numero_processo`, `bolsa`) VALUES
('20260000000001', 'PBD-2026-001', 1),
('20260000000002', 'PBD-2026-001', 0),

('20260000000003', 'PBD-2026-002', 1),
('20260000000004', 'PBD-2026-002', 0),

('20260000000005', 'PBD-2026-003', 1),
('20260000000006', 'PBD-2026-003', 0),

('20260000000007', 'PBD-2026-004', 1),
('20260000000008', 'PBD-2026-004', 0),

('20260000000009', 'PBD-2026-005', 0),
('20260000000010', 'PBD-2026-005', 1),

('20260000000011', 'PBD-2026-006', 1),
('20260000000012', 'PBD-2026-006', 0),

('20260000000013', 'PBD-2026-007', 0),
('20260000000014', 'PBD-2026-007', 1);


-- ============================================================
-- 11. SERVIDOR_has_PROJETO 
-- bolsa: 1 = SIM | 0 = NÃO
-- ============================================================

INSERT INTO `SERVIDOR_has_PROJETO`
(`SERVIDOR_siape`, `PROJETO_numero_processo`, `bolsa`) VALUES
('9000001', 'PBD-2026-001', 0),
('9000002', 'PBD-2026-002', 1),
('9000003', 'PBD-2026-004', 0),
('9000004', 'PBD-2026-005', 1),
('9000005', 'PBD-2026-007', 0);


-- ============================================================
-- CRIAÇÃO INDICES 
-- ============================================================

CREATE INDEX idx_servidor_nome
ON SERVIDOR (nome);

CREATE INDEX idx_aluno_nome
ON ALUNO (nome);

CREATE INDEX idx_projeto_situacao
ON PROJETO (situacao);

COMMIT;

