% clear
% res = residue(x,param,data,solve,1);
solve.optimization = true;
solve.determineInitDate = true;
solve.determine = [true false];
solve.winsize = 20;

% optimfunction_name = 'ga'; maxIter = 50;
optimfunction_name = 'patternsearch'; maxIter = 100;
optimfunction = str2func(optimfunction_name);

tic
country = 'py';

param.alp = 1/3;
param.gam = 1/10;

if strcmp(country,'py')
param.t0 = datenum('03/07/2020');
param.tf = datenum('08/10/2020');
param.filename = 'py';

param.N  = 7e6;
param.E0 = 0;
param.I0 = 1;
% param.nstep = 10;
end

data.all = readtable('../data/DatosMazzolenni.csv');
data.diario = data.all.Positivo; data.diario(isnan(data.diario))=0;
data.exterior = data.all.Exterior; data.exterior(isnan(data.exterior))=0;
data.date = data.all.date;

data.acumulado = cumsum(data.diario);

param.R0 = data.acumulado(1);
param.im = data.exterior;

param.time  = (datenum(param.t0):datenum(param.tf))';
param.ntime = length(param.time);

param.beta = 0.25 * ones(param.ntime,1);

options = optimoptions(optimfunction,'Display','final');
if strcmp(optimfunction_name,'ga')
  options.MaxGenerations = maxIter;
else
  options.MaxIterations = maxIter;
  options.MaxFunctionEvaluations = 1e6;
end

e0 = 0:15;
i0 = 0:15;
[E0,I0] = meshgrid(e0,i0);

param.solve = 1;
for winsize = 5:15
  error_win = zeros(size(E0));
  param.time_winsize = param.time(1:winsize);
  param.id_compare = 1:winsize;
  for i = 1:length(e0)
    for j = 1:length(i0)
      x = [e0(i) i0(j)];
      res = residue(x,param,data);
      error_win(j,i) = res;
    end
  end
  figure(winsize); pcolor(e0,i0,error_win); shading interp
end
toc
fprintf('\n');

%%
% function [c,ceq] = mycon(x,param)
% ind = param.nbet(1):param.nbet(2);
% xend = -x(1)*(param.time(ind(end))-param.time(ind(1)))+x(2);
% c = -xend;    % Compute nonlinear inequalities at x.
% ceq = [];   % Compute nonlinear equalities at x.
% end
%%

function res = residue(x,param,data)
if param.solve == 1
  x = round(x);
  param.E0 = x(1);
  param.I0 = x(2);
elseif param.solve == 2
  param.beta(param.i_beta:end) = x;
end

y0 = [param.N-(param.E0+param.I0+param.R0); param.E0; param.I0; param.R0];
[t,y] = ode45(@seir3,param.time_winsize,y0,[],param);

cumI = y(:,4); diffI = diff(cumI);
k1 = 0.5;
ndata = length(param.id_compare);
res = k1*norm(data.acumulado(param.id_compare) - cumI(param.id_compare),2)/ndata ...
  +(1-k1)*norm(data.diario(param.id_compare(1:end-1)) - diffI(param.id_compare(1:end-1)),2)/(ndata-1);
% if isnan(res); res = 1e10; end

end

%% 
function fun = seir3(t,y,param)
S = y(1); E = y(2); I = y(3);
id = find(param.time<=t,1,'last');
beta = param.beta(id);
Im = param.im(id);
fun = [-beta * S * I / param.N;
    beta * S * I / param.N - param.alp * E;
    param.alp * E - param.gam * I;
    param.gam * I + Im];

end
