'''The exact one-attempt tension Foley recipe (mỏ vịt V16/V17).'''

def nhip_mo_bi_vuong(k,noise,pitch):
    '''k is a beat; noise/pitch take the published synthesis signatures.'''
    noise(k,.112,.145,460,3150,-.16,.054)
    noise(k+.12,.148,.082,790,3650,-.07,.004,True)
    pitch(k+.12,387,215,.177,.136,-.064,col=.088,r=3.38)
    pitch(k+.15,178,105,.089,.154,.041,col=.035,r=3.42)
    noise(k+.61,.061,.105,500,2080,-.09,.017)
    pitch(k+.62,292,218,.061,.099,-.042,col=.072,r=3.05)
