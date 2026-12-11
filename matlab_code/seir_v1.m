% clear
% res = residue(x,param,data,solve,1);
solve.optimization = true;
% solve.determineInitDate = true;
solve.determine = [false true];
solve.winsize = 35;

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
% param.E0 = 0;
% param.I0 = 1;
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


if solve.optimization == true
  if solve.determine(1) == true
    param.solve = 1;
    nvalue = [1 1]; xmin = [0 0]; xmax = [10 10];
    E0_values = []; I0_values = []; error_values = [];
    figure(3); plot(param.time(1:20),data.acumulado(1:20),'o'); hold on
    for winsize = 5:15
      param.time_winsize = param.time(1:winsize);
      param.id_compare = 1:winsize;
      [x,fval] = optimfunction(@(x)residue(x,param,data),nvalue,[],[],[],[],xmin,xmax,[],options);
      x = round(x);
      param.E0 = x(1); param.I0 = x(2);
      E0_values = [E0_values; param.E0];
      I0_values = [I0_values; param.I0];
      error_values = [error_values; fval];
      fprintf('%i\t%i\t%e\n',x,fval)
      y0 = [param.N-(param.E0+param.I0+param.R0); param.E0; param.I0; param.R0];
      [t,y] = ode45(@seir3,param.time_winsize,y0,[],param);
      cumI = y(:,4);
      figure(3); plot(t,cumI);
    end
    figure(1); plot(5:15,E0_values,5:15,I0_values)
    legend('E0','I0')
    figure(2); plot(5:15,error_values)
    legend('error')
    figure(3); hold off
  end
  
  param.E0 = 8;
  param.I0 = 1;
  if solve.determine(2) == true
    param.solve = 2;
    nvalue = 0.25;
    winsize = solve.winsize;
    error_res = zeros(param.ntime,1);
    for i = 1:param.ntime-winsize
      param.time_winsize = param.time(1:(i+winsize-1));
      param.id_compare = 1:(i+winsize-1);
      param.i_beta = i;
      xmin = 0; xmax = 2;
      [x,fval] = optimfunction(@(x)residue(x,param,data),nvalue,[],[],[],[],xmin,xmax,[],options);
      param.beta(param.i_beta:end) = x;
      error_res(param.i_beta) = fval;
      nvalue = x;
    end
    y0 = [param.N-param.E0-param.I0; param.E0; param.I0; param.R0];
    [t,y] = ode45(@seir3,param.time_winsize,y0,[],param);
    cumI = y(:,4);
    figure(4); plot(param.time_winsize,data.acumulado(param.id_compare),'o'); hold on
    plot(t,cumI); hold off
    datetick('x','mm/dd');

%   rt = param.function_bet * (param.contact(1)*param.lambda(1)+param.contact(2)*param.lambda(2))/(sum(param.gamma.*param.lambda));
    figure(8); plot(param.time_winsize,param.beta(param.id_compare)); datetick('x','mm/dd');
    filename = ['beta_winsize_' num2str(winsize,'%2.2i') '.dat'];
    savefile = [param.time_winsize param.beta(param.id_compare)];
    save(filename, '-ascii','-double', 'savefile');

  end  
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
