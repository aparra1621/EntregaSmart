
USE sistema_pedidos_entregas;

-- Crear usuario exclusivo para la API
CREATE USER 'api_pedidos'@'localhost'
IDENTIFIED BY 'ESCRIBE_TU_:CONTRASEÑA';

-- Otorgar permisos necesarios
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE
ON sistema_pedidos_entregas.*
TO 'api_pedidos'@'localhost';

-- Verificar los permisos asignados
SHOW GRANTS FOR 'api_pedidos'@'localhost';
