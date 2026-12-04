#!/usr/bin/env python3

import sys

import numpy as np

from fasta import readFASTA


#====================#
# Read in parameters #
#====================#

# The scoring matrix is assumed to be named "sigma_file" and the 
# output filename is assumed to be named "out_file" in later code

#bash should be ./script.py sigma_file out_file /path/to/fastA gap_penalty




sigma_file = sys.argv[1]
out_file = sys.argv[2]
fastA = sys.argv[3]
gap_penalty = float(sys.argv[4])

# Read the scoring matrix into a dictionary
fs = open(sigma_file)
sigma = {}
alphabet = fs.readline().strip().split()
for line in fs:
	line = line.rstrip().split()
	for i in range(1, len(line)):
		sigma[(alphabet[i - 1], line[0])] = float(line[i])
fs.close()

# Read in the actual sequences using readFASTA

input_sequences = readFASTA(open(fastA))

seq1_id, sequence1 = input_sequences[0]
seq2_id, sequence2 = input_sequences[1]

#=====================#
# Initialize F matrix #
#=====================#

#Create Scoring Matrix =  length of sequence + 1 for gap

n = len(sequence1)
m = len(sequence2)
F_matrix = np.zeros((n+1, m+1), int) #Create empty matrix to store penalties as integers
##HINT: With sequence 1 of length m and sequence 2 of length n, both matrices should be of size (m+1)×(n+1), to account for potential leading gaps in either sequence.


for i in range(1, n + 1):
    F_matrix[i, 0] = F_matrix[i-1, 0] + gap_penalty
    # Alternative way to write this: F_matrix[i, 0] = gap_penalty * i

for i in range(1, m + 1):
    F_matrix[0, i] = F_matrix[0, i-1] + gap_penalty


#=============================#
# Initialize Traceback Matrix #
#=============================#	

#AI: I asked for help in this step, clarifying which direction goes ip and which direction goes

traceback_matrix = np.zeros((n+1, m+1), dtype=str)

for i in range(1, n + 1):
    traceback_matrix[i, 0] = "u"

for j in range(1, m + 1):
    traceback_matrix[0, j] = "l"



#===================#
# Populate Matrices #
#===================#
for x in range(1, n + 1):
    for y in range(1, m + 1):
        up_score = F_matrix[x - 1, y] + gap_penalty
        diagonal_score = F_matrix[x - 1, y - 1] + sigma[(sequence1[x - 1], sequence2[y - 1])] #error here corrected by AI
        left_score = F_matrix[x, y - 1] + gap_penalty
        best_score = max(up_score, diagonal_score, left_score)
        F_matrix[x, y] = best_score
        if diagonal_score == best_score:
            traceback_matrix[x, y] = "d"
        elif left_score == best_score:
            traceback_matrix[x, y] = "l"
        else:
            traceback_matrix[x, y] = "u"
      

#========================================#
# Follow traceback to generate alignment # Populating the matrices
#========================================#

# The aligned sequences are assumed to be strings named sequence1_aligment
# and sequence2_alignment in later code

#if at any point there is a tie between aligning, a gap in sequence 1, or a gap in sequence 2, resolve the tie in this order: aligning -> gap in sequence 1 -> gap in sequence 2

sequence1_alignment = ""
sequence2_alignment = ""
x = n
y = m

while x > 0 or y > 0:
    if traceback_matrix[x, y] == "d":
        sequence1_alignment = sequence1[x - 1] + sequence1_alignment
        sequence2_alignment = sequence2[y - 1] + sequence2_alignment
        x -= 1
        y -= 1
    elif traceback_matrix[x, y] == "l":
        sequence1_alignment = "-" + sequence1_alignment
        sequence2_alignment = sequence2[y - 1] + sequence2_alignment
        y -= 1
    else:
        sequence1_alignment = sequence1[x - 1] + sequence1_alignment
        sequence2_alignment = "-" + sequence2_alignment
        x -= 1


#=================================#
# Generate the identity alignment #
#=================================#

# This is just the bit between the two aligned sequences that
# denotes whether the two sequences have perfect identity
# at each position (a | symbol) or not.

identity_alignment = ''
for i in range(len(sequence1_alignment)):
	if sequence1_alignment[i] == sequence2_alignment[i]:
		identity_alignment += '|'
	else:
		identity_alignment += ' '


#===========================#
# Write alignment to output #
#===========================#

output = open(out_file, 'w')

for i in range(0, len(identity_alignment), 100):
	output.write(sequence1_alignment[i:i+100] + '\n')
	output.write(identity_alignment[i:i+100] + '\n')
	output.write(sequence2_alignment[i:i+100] + '\n\n\n')

gaps1 = sequence1_alignment.count("-")
gaps2 = sequence2_alignment.count("-")
matches = identity_alignment.count("|")

identity1 = matches / len(sequence1) * 100
identity2 = matches / len(sequence2) * 100
score = F_matrix[n, m]

output.close()  

#=============================#
# Calculate sequence identity #
#=============================#

gaps1 = sequence1_alignment.count("-")
gaps2 = sequence2_alignment.count("-")
matches = identity_alignment.count("|")

identity1 = matches / len(sequence1) * 100
identity2 = matches / len(sequence2) * 100
score = F_matrix[n, m]
      

#======================#
# Print alignment info #
#======================#

print("Gaps in sequence 1:", gaps1) #The number of gaps in each sequence
print("Gaps in sequence 2:", gaps2) #The number of gaps in each sequence
print("Percent identity, sequence 1:", identity1) #The percent sequence identity for each sequence
print("Percent identity, sequence 2:", identity2) #The percent sequence identity for each sequence
print("Alignment score:", score) #The score of the alignment


# You need the number of gaps in each sequence, the sequence identity in
# each sequence, and the total alignment score
