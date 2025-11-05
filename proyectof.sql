--Usuario
CREATE TABLE usuario (
    id_usuario SERIAL NOT NULL, 
    nombre_usuario VARCHAR(50) NOT NULL UNIQUE,
    contrasena VARCHAR(50) NOT NULL,
    rol VARCHAR(20) NOT NULL,
	PRIMARY KEY(id_usuario)
);

--1 Cliente
CREATE TABLE cliente (
id_cliente serial not null, 
nombre_cliente varchar(50) not null unique,
direccion varchar(50) not null,
telefono varchar(15) not null,
correo varchar(100) not null,
PRIMARY KEY (id_cliente)
)

--2 Producto
CREATE TABLE producto(
id_producto serial not null,
nombre_producto varchar(50) not null unique,
precio decimal(10,2) not null,
PRIMARY KEY(id_producto) 
)

--3 Ingredientes
CREATE TABLE ingrediente(
id_ingrediente serial not null,
nombre_ingrediente varchar(50) not null unique,
PRIMARY KEY(id_ingrediente)
)

--4 Forma pago
CREATE TABLE forma_pago(
id_forma_pago serial not null,
forma_pago varchar(50) not null unique,
PRIMARY KEY(id_forma_pago)
)

--5 Producto_Ingrediente
CREATE TABLE producto_ingrediente (
id_producto INT not null,
id_ingrediente INT not null,
cantidad decimal(10,2) not null,
PRIMARY KEY (id_producto, id_ingrediente),
FOREIGN KEY (id_producto) REFERENCES producto(id_producto),
FOREIGN KEY (id_ingrediente) REFERENCES ingrediente(id_ingrediente)
)

--6 Pedido
CREATE TABLE pedido (
id_pedido serial not null,
id_cliente int not null,
fecha date not null,
id_forma_pago int,
total decimal(10,2),
PRIMARY KEY(id_pedido),
FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente),
FOREIGN KEY (id_forma_pago) REFERENCES forma_pago(id_forma_pago)
)

--7 Detalle_pedido
CREATE TABLE detalle_pedido (
id_detalle serial not null,
id_pedido int not null,
id_producto int not null,
cantidad int not null,
subtotal DECIMAL(10,2) not null,
PRIMARY KEY(id_detalle),
FOREIGN KEY (id_pedido) REFERENCES pedido(id_pedido),
FOREIGN KEY (id_producto) REFERENCES producto(id_producto)
)

--Scrpit de datos pizzeria

--Tabla usuario
INSERT INTO usuario (nombre_usuario, contrasena, rol) VALUES
('Andres', '1234', 'administrador'),
('mgleman', '1722872312', 'vendedor');

--Tabla cliente
INSERT INTO cliente(
	nombre_cliente, direccion, telefono, correo)
	VALUES 
	('juanperez', 'Av. Libertad 123', 987654321, 'juanperez@gmail.com'),
	('mariagomez', 'Calle Balzar 456', 987123456, 'mariagomez@yahoo.com'),
	('carloslopez', 'Av. Quito 789', 985632147, 'carloslopez@hotmail.com'),
  	('luismartinez', 'Av. Amazonas 321', 987112233, 'luismartinez@gmail.com'),
  	('anamartinez', 'Av. Colón 654', 986445566, 'anamartinez@outlook.com'),
  	('pedroalvarez', 'Av. Mariscal 89', 984556677, 'pedroalvarez@hotmail.com'),
  	('sofiagonzalez', 'Av. 9 de Octubre 100', 985665544, 'sofiagonzalez@yahoo.com'),
  	('ricardocastro', 'Calle Bolívar 250', 987223344, 'ricardocastro@gmail.com');

--Tabla producto
INSERT INTO producto (nombre_producto, precio) VALUES
('Pizza Hawaiana', 8.50),
('Pizza Pepperoni', 9.00),
('Pizza Vegetariana', 7.75);

--Ingredientes
INSERT INTO ingrediente (nombre_ingrediente) VALUES
('Queso Mozzarella'),
('Jamón'),
('Piña'),
('Pepperoni'),
('Pimiento'),
('Champiñones'),
('Aceitunas'),
('Anchoas'),
('Cebolla'),
('Chorizo'),
('Albahaca');

--Forma_pago
INSERT INTO forma_pago (forma_pago) VALUES
('Efectivo'),
('Tarjeta de debito'),
('Tarjeta de crédito'),
('Transferencia');

--producto_ingrediente
INSERT INTO producto_ingrediente (id_producto, id_ingrediente, cantidad) VALUES
(1, 1, 100),  -- Queso
(1, 2, 50),   -- Jamón
(1, 3, 50);   -- Piña

INSERT INTO producto_ingrediente (id_producto, id_ingrediente, cantidad) VALUES
(2, 1, 100),  -- Queso
(2, 4, 60);   -- Pepperoni

INSERT INTO producto_ingrediente (id_producto, id_ingrediente, cantidad) VALUES
(3, 1, 100),  -- Queso
(3, 5, 40),   -- Pimiento
(3, 6, 40);   -- Champiñones

--pedido

INSERT INTO pedido (id_cliente, fecha, id_forma_pago, total) VALUES
(1, '2025-08-05', 1, 17.50),  -- 1 Pizza Hawaiana y 1 Pepperoni
(2, '2025-08-05', 2, 7.75),  -- 1 Vegetariana
(4, '2025-08-06', 3, 18.00),  -- Usuario 4 paga con Tarjeta de crédito
(5, '2025-08-06', 2, 7.75),   -- Usuario 5 paga con Tarjeta de débito
(6, '2025-08-07', 4, 24.75),  -- Usuario 6 paga con Transferencia
(7, '2025-08-07', 1, 16.75),  -- Usuario 7 paga en Efectivo
(8, '2025-08-07', 3, 25.25);

--detalle pedido

INSERT INTO detalle_pedido (id_pedido, id_producto, cantidad, subtotal) VALUES
(1, 1, 1, 8.50), 
(1, 2, 1, 9.00), 
(2, 3, 1, 7.75), 
(3, 2, 2, 18.00),
(4, 3, 1, 7.75),
(5, 1, 2, 17.00),
(5, 3, 1, 7.75),
(6, 2, 1, 9.00),
(6, 3, 1, 7.75),
(7, 1, 1, 8.50),
(7, 2, 1, 9.00),
(7, 3, 1, 7.75);
