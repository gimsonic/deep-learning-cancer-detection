"""Serializable frozen ensembles containing the existing verified V3 networks."""
from model_layers import keras,tf

class FrozenEnsemble(keras.Model):
    def __init__(self,networks,**kwargs):
        super().__init__(**kwargs)
        self.networks=networks
        self.trainable=False
        self.functions=[tf.function(lambda x,m=m:m(x,training=False),
            input_signature=[tf.TensorSpec([None,*m.input_shape[1:]],tf.float32)],jit_compile=False)
            for m in networks]
    def probability(self,index,x):return tf.math.sigmoid(self.functions[index](x))
    def get_config(self):
        return {**super().get_config(),'networks':[keras.saving.serialize_keras_object(m) for m in self.networks]}
    @classmethod
    def from_config(cls,config):
        config['networks']=[keras.saving.deserialize_keras_object(m) for m in config['networks']]
        return cls(**config)
    def build(self,input_shape):
        # All embedded Functional models are already built and contain their weights.
        super().build(input_shape)

@keras.saving.register_keras_serializable(package='FrozenV3')
class NormalAbnormalEnsemble(FrozenEnsemble):
    def call(self,x,training=False):
        maps={}
        for i,name in enumerate(('detector_seed123','detector_seed42','balanced_detector_2026')):
            a=self.probability(i,x)
            b=tf.reverse(self.probability(i,tf.reverse(x,axis=[3])),axis=[3])
            maps[name]=(a+b)/2
        maps['proposal_ensemble']=tf.reduce_mean(tf.stack([maps['detector_seed123'],maps['detector_seed42']]),axis=0)
        return maps

@keras.saving.register_keras_serializable(package='FrozenV3')
class MalignantBenignEnsemble(FrozenEnsemble):
    def __init__(self,networks,new_weight=.25,**kwargs):
        super().__init__(networks,**kwargs);self.new_weight=float(new_weight)
    def get_config(self):return {**super().get_config(),'new_weight':self.new_weight}
    def call(self,inputs,training=False):
        patches,views=inputs
        predictions=[]
        for i in (0,1):
            p=(self.probability(i,patches)+self.probability(i,tf.reverse(patches,axis=[3]))
                +self.probability(i,tf.reverse(patches,axis=[2])))/3
            predictions.append(p)
        old=tf.cast(tf.reduce_mean(tf.stack(predictions),axis=0),tf.float64)
        new=tf.cast((self.probability(2,views)+self.probability(2,tf.reverse(views,axis=[3])))/2,tf.float64)
        return self.new_weight*new+(1-self.new_weight)*old
