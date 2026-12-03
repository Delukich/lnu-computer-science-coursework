p_Read_Vector_1;

% Варіант 14 (парний): каскадна мережа (newcf), активаційні функції logsig та tansig
net = newcf(P, T, [16 12], {'logsig','tansig'});

% Алгоритм 14 варіанта: градієнтного спуску зі збуренням
net.trainFcn='traingdm';

net.performFcn = 'mse';
net.trainParam.epochs = 1500;
net.trainParam.goal = 1E-2; 
net.trainParam.time = 5 * 60;
net.trainParam.max_fail = 10;
net.divideFcn = '';

[net, tr] = train(net, P, T, [], [], [], []);
ep1 = tr.epoch;
mse1 = tr.perf;

disp('Кількість епох:');
disp(ep1);
disp('Остання помилка (MSE):');
disp(mse1);

save("Networks/net_mse2.mat")