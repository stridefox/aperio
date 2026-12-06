-- features/research/experiments/sql/functions.sql
-- SQL functions used only by the experiments feature. Move a function to database/researchinfo/sql/functions/ once another feature needs it.
-- Status: placeholder - not implemented yet.


USE aperio_research_catalog;



DELIMITER $$


CREATE FUNCTION validate_title(title VARCHAR(45))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Research | Validate experiment title for ExperimentDetails."
BEGIN
-- TODO: Add title validation function as needed
    RETURN TRUE;
END$$

-- Did I just throw every unit I could think of? Yes. Is that sustainable? Probably not. We'll have to revisit.
CREATE FUNCTION validate_metric(metric VARCHAR(10))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Research | Validate experiment metric for ExperimentResults."
BEGIN
    RETURN LOWER(TRIM(metric)) IN ('mean', 'median', 'mode', 'stddev', 'variance', 'amps', 'amperes', 'volts', 'watts', 'joules', 'newtons', 'pascals', 'deg c', 'deg f', 'kelvin', 'degrees', 'radians', 'percent', 'min', 'max', 'sum', 'score', 'g', 'grams', 'kg', 'mg', 'lb', 'oz', 'units', 'm', 'meters', 'cm', 'mm', 'km', 'in', 'inches', 'ft', 'feet', 'yd', 'yards', 'mi', 'miles', 'calories', 'dyn', 'ppp', 'kcal','acres', 'sqft', 'sqin', 'liters', 'gallons', 'quarts', 'pints', 'cups', 'l', 'floz', 'ml', 'cl', 'dl', 's', 'seconds','ms', 'ns', 'min', 'minutes', 'h', 'hours', 'days',  'gdp', 'cpi', 'points','weeks', 'months', 'years', 'lumens', 'lux', 'moles', 'hertz', 'ohms', 'bits', 'bytes', 'kb', 'mb', 'horsepower', 'psi', 'atm', 'bar', 'torr', 'celsius', 'fahrenheit');
END$$




DELIMITER ;