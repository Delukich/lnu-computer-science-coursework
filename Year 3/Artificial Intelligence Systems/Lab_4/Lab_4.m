%  ВАРІАНТ №14
my_trapmf = @(x, p) max(min(min((x - p(1)) / max(p(2) - p(1), eps), 1), (p(4) - x) / max(p(4) - p(3), eps)), 0);

% ВХІДНІ ЗМІННІ 
% Попит на продукцію (від 0 до 100%)
demand = 75;
% Наявність сировини (від 0 до 100%)
materials = 80;

% Вектор вихідної змінної (Обсяг виробництва від 0 до 1000 одиниць)
out_univ = 0:10:1000;

% НЕЧІТКІ МНОЖИНИ
% Для вхідної змінної "Попит":
demand_low = my_trapmf(demand, [0 0 30 50]);
demand_medium = my_trapmf(demand, [30 50 70 90]);
demand_high = my_trapmf(demand, [70 90 100 100]);

% Для вхідної змінної "Сировина":
mat_scarce = my_trapmf(materials, [0 0 20 40]);
mat_sufficient = my_trapmf(materials, [20 40 60 80]);
mat_abundant = my_trapmf(materials, [60 80 100 100]);

% Для вихідної змінної "Обсяг виробництва":
prod_stop = my_trapmf(out_univ, [0 0 100 200]);
prod_low = my_trapmf(out_univ, [100 200 400 500]);
prod_normal = my_trapmf(out_univ, [400 500 700 800]);
prod_max = my_trapmf(out_univ, [700 850 1000 1000]);

% БАЗА ПРАВИЛ

% Правило №1: Якщо попит високий І сировини багато, то обсяг максимальний.
rule1_weight = min(demand_high, mat_abundant);
rule1_out = min(rule1_weight, prod_max);

% Правило №2: Якщо попит низький АБО сировини мало, то обсяг зупинити.
rule2_weight = max(demand_low, mat_scarce);
rule2_out = min(rule2_weight, prod_stop);

% Правило №3: Якщо попит середній І (НІ сировини мало), то обсяг нормальний.
rule3_weight = min(demand_medium, 1 - mat_scarce);
rule3_out = min(rule3_weight, prod_normal);

% Правило №4: Якщо (НІ попит високий) І сировини достатньо, то обсяг нормальний.
rule4_weight = min(1 - demand_high, mat_sufficient);
rule4_out = min(rule4_weight, prod_normal);

% Правило №5: Якщо попит низький І (НІ сировини мало), то обсяг малий.
rule5_weight = min(demand_low, 1 - mat_scarce);
rule5_out = min(rule5_weight, prod_low);

% АГРЕГАЦІЯ ТА ДЕФАЗИФІКАЦІЯ
% Об'єднання усіх вихідних множин (max)
res_union = max([rule1_out; rule2_out; rule3_out; rule4_out; rule5_out]);

% Дефазифікація (Centroid)
if sum(res_union) == 0
    res = 0; 
else
    res = sum(res_union .* out_univ) / sum(res_union);
end

% Результат:
fprintf('Рекомендований обсяг виробництва: %.2f одиниць\n', res);

% Візуалізація результату
figure;
plot(out_univ, res_union, 'LineWidth', 2);
title('Результуюча нечітка множина обсягу виробництва');
xlabel('Обсяг виробництва (одиниці)');
ylabel('Ступінь належності');
grid on;