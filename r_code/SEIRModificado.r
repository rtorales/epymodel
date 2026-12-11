data_filename <- '../data/DatosMazzolenni.csv'
data <- read.csv(data_filename, encoding='UTF-8')
imported <- data['Exterior']
imported <- transform(imported, Exterior=ifelse(is.na(Exterior), 0, Exterior))
daily    <- data['Positivo']
daily    <- transform(daily, Positivo=ifelse(is.na(Positivo), 0, Positivo))

initial_time  <- 0
final_time    <- 150
delta_time    <- 1
time_instants <- seq(initial_time, final_time, by=delta_time)

## time_instants must be smaller or equal to imported data
stopifnot(length(time_instants) < nrow(imported))

indexToTimeInstant <- function(index)  {initial_time + delta_time*(index-1)}
timeInstantToIndex <- function(instant){(instant-initial_time)/delta_time + 1}

population_size <- 7000000
E_initial <- 0
I_initial <- 1
R_initial <- 0
S_initial <- population_size - (E_initial + I_initial + R_initial)

initialState <- c(S=S_initial, E=E_initial, I=I_initial, R=R_initial)
parameters <- c(alpha=1/3, beta=1/4, gamma=1/10, N=population_size, imported=imported)

model <- function(time, state, params){
    with( as.list(c(state, params)), {

        data_index <- timeInstantToIndex(time)
        today <- imported[data_index, ]
        
        dS <- -beta*S*I/N
        dE <-  beta*S*I/N -alpha*E
        dI <-              alpha*E -gamma*I
        dR <-                       gamma*I +today        
        
        list(c(dS, dE, dI, dR))
    })
}

library(deSolve)
out <- ode(y=initialState, times=time_instants, func=model, parms=parameters, method='ode45')
plot(out, xlab='time', ylab='-')
